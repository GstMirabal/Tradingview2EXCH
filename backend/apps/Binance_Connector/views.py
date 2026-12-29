import logging

from binance.error import ClientError
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import BinanceParamsSerializer
from .services import UNKNOWN_OUTCOME_MESSAGE, binance_service, outcome_is_unknown

logger = logging.getLogger('project')


def _failed_order_response(error: Exception) -> Response:
    """Build the response for an order that did not complete.

    Must be called from an `except` block, so the traceback reaches the log.

    Args:
        error: The exception raised while placing the order.

    Returns:
        504 when the order may have executed, 400 when the exchange refused it,
        500 on any other failure.
    """
    if outcome_is_unknown(error):
        logger.exception('Order outcome unknown, reconcile before resubmitting')
        return Response(
            {'error': UNKNOWN_OUTCOME_MESSAGE},
            status=status.HTTP_504_GATEWAY_TIMEOUT,
        )
    if isinstance(error, ClientError):
        return Response(
            {'error': f'Binance Client Error: {error.error_message}'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    logger.exception('Internal server error')
    return Response(
        {'error': 'Internal server error.'},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


class BinanceParamsView(APIView):
    """API view to handle direct Binance order submissions.

    This is an internal/admin tool for submitting orders outside the
    TradingView webhook flow, so it requires an authenticated staff session
    rather than the webhook passphrase.
    """

    permission_classes = [IsAdminUser]

    @swagger_auto_schema(
        operation_description='Receive data and execute order on Binance',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'exchange': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Exchange associated with the alert',
                    example='BINANCE',
                ),
                'symbol': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Symbol associated with the alert',
                    example='BTCUSDT',
                ),
                'side': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Side associated with the alert (e.g., BUY or SELL)',
                    example='BUY',
                ),
                'type': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Type of alert',
                    example='MARKET',
                ),
                'size': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Size associated with the alert',
                    example='0.00015',
                ),
            },
        ),
        responses={
            200: 'Operation completed successfully',
            400: 'Bad Request',
            500: 'Internal Server Error',
            504: 'Order outcome unknown; reconcile before resubmitting',
        },
        operation_id='Binance Params',
    )
    def post(self, request: Request) -> Response:
        """Validate the submitted order parameters and execute them on Binance.

        Args:
            request: The incoming DRF request carrying the order payload.

        Returns:
            200 with the Binance response on success, 400 on invalid payload
            or a refused order, 504 when the order may have executed, 500 on
            an unexpected failure.
        """
        serializer = BinanceParamsSerializer(data=request.data)
        if not serializer.is_valid():
            logger.error('Invalid Binance params: %s', serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            serializer.save()
            response = binance_service.execute_order(
                symbol=serializer.data.get('symbol'),
                side=serializer.data.get('side'),
                order_type=serializer.data.get('type'),
                quantity=serializer.data.get('size'),
            )
            return Response(
                {'message': 'Order processed successfully', 'response': response},
                status=status.HTTP_200_OK,
            )
        # API boundary: never leak a 500 traceback, always log + respond JSON.
        except Exception as e:  # noqa: BLE001
            return _failed_order_response(e)


class BinanceStatusView(APIView):
    """API view exposing Binance system/account status for operational checks."""

    permission_classes = [IsAdminUser]

    @swagger_auto_schema(
        operation_description='Check Binance system status and account assets',
        responses={
            200: 'Status retrieved successfully',
            503: 'At least one check failed; its field is null',
        },
        operation_id='Binance Status',
    )
    def get(self, request: Request) -> Response:
        """Return Binance system status and account asset information.

        Args:
            request: The incoming DRF request.

        Returns:
            200 with the combined system status and user assets payload, or
            503 with the same shape when a check failed and its field is null.
        """
        payload = {
            'system_status': binance_service.get_system_status(),
            'user_assets': binance_service.get_user_assets(),
        }
        # `is None`, not falsiness: an empty asset list is a valid answer.
        failed = any(value is None for value in payload.values())
        return Response(
            payload,
            status=status.HTTP_503_SERVICE_UNAVAILABLE
            if failed
            else status.HTTP_200_OK,
        )
