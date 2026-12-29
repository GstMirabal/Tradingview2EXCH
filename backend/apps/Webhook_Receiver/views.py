import logging

from binance.error import ClientError
from django.db import IntegrityError, transaction
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import serializers, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.Binance_Connector.services import (
    UNKNOWN_OUTCOME_MESSAGE,
    binance_service,
    outcome_is_unknown,
)
from apps.core.permissions import HasWebhookPassphrase

from .models import Webhook
from .serializers import WebhookSerializer

logger = logging.getLogger('project')

ORDER_ACCEPTED = 'Webhook received and processed by exchange'
ORDER_ACCEPTED_UNRECORDED = (
    'Order accepted by the exchange, but its status could not be recorded; '
    'do not resubmit it.'
)


def _find_alert(raw_order_id: object) -> Webhook | None:
    """Look up the stored alert a request refers to.

    Args:
        raw_order_id: The `order_id` exactly as the request carries it.

    Returns:
        The stored alert, or None. A value the field refuses matches nothing
        here; the serializer then reports it as a 400.
    """
    try:
        order_id = serializers.CharField().run_validation(raw_order_id)
    except serializers.ValidationError:
        return None
    return Webhook.objects.filter(order_id=order_id).first()


def _claim_retry(alert: Webhook) -> bool:
    """Take the exclusive right to retry a REJECTED alert.

    The conditional UPDATE is what makes a retry exclusive: of several requests
    that read the same REJECTED row, only one can move it to PENDING.

    Args:
        alert: The row to claim.

    Returns:
        False when another request claimed it first.
    """
    claimed = Webhook.objects.filter(
        pk=alert.pk, execution_status=Webhook.ExecutionStatus.REJECTED
    ).update(execution_status=Webhook.ExecutionStatus.PENDING)
    return claimed == 1


def _persist_alert(
    serializer: WebhookSerializer, existing: Webhook | None
) -> Webhook | None:
    """Record the alert as PENDING, claiming the row first when it is a retry.

    Claim and save share a transaction, so a failed save leaves the alert
    retryable.

    Args:
        serializer: The already validated alert.
        existing: The REJECTED row being retried, or None for a new alert.

    Returns:
        The saved alert, or None when another request claimed the retry first.

    Raises:
        IntegrityError: If a concurrent request created the same `order_id`.
    """
    with transaction.atomic():
        if existing and not _claim_retry(existing):
            return None
        return serializer.save(execution_status=Webhook.ExecutionStatus.PENDING)


def _record_outcome(webhook: Webhook, outcome: Webhook.ExecutionStatus) -> bool:
    """Store what happened to the order, without hiding it if that fails.

    Args:
        webhook: The alert whose exchange call has finished.
        outcome: The status to store.

    Returns:
        False when the database refused it. The alert then stays PENDING, which
        blocks a resend, and the log carries the outcome.
    """
    webhook.execution_status = outcome
    try:
        webhook.save(update_fields=['execution_status'])
    except Exception:  # noqa: BLE001
        logger.exception(
            'Outcome %s of order_id %s could not be recorded; the alert stays '
            'PENDING and blocked pending manual reconciliation',
            outcome,
            webhook.order_id,
        )
        return False
    return True


def _failed_order_response(webhook: Webhook, error: Exception) -> Response:
    """Record why the exchange call failed and build the matching response.

    Must be called from an `except` block, so the traceback reaches the log.

    Args:
        webhook: The alert whose order failed.
        error: The exception raised by the exchange call.

    Returns:
        400 when the exchange refused the order, 504 when the order may have
        executed, 500 on any other failure.
    """
    unknown = outcome_is_unknown(error)
    if isinstance(error, ClientError) and not unknown:
        # The exchange answered and refused. The order provably did not
        # execute, so this alert stays retryable.
        logger.warning(
            'Order rejected by Binance: %s (%s)', webhook.order_id, error.error_message
        )
        _record_outcome(webhook, Webhook.ExecutionStatus.REJECTED)
        return Response(
            {'error': f'Binance Client Error: {error.error_message}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Anything else leaves it unproven whether the order reached the exchange.
    # Resending could place a second real order, so it is NOT reopened.
    logger.exception(
        'Webhook processing failed with an undetermined outcome; '
        'order_id %s is blocked pending manual reconciliation',
        webhook.order_id,
    )
    _record_outcome(webhook, Webhook.ExecutionStatus.UNKNOWN)
    if unknown:
        return Response(
            {'error': UNKNOWN_OUTCOME_MESSAGE},
            status=status.HTTP_504_GATEWAY_TIMEOUT,
        )
    return Response(
        {'error': 'Internal error processing webhook.'},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


class WebhookReceivedView(APIView):
    """API view to handle receiving new webhooks from TradingView."""

    permission_classes = [HasWebhookPassphrase]
    throttle_scope = 'webhook'

    @swagger_auto_schema(
        operation_description='Receive a new webhook and forward it to Binance',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'symbol': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Symbol associated with the alert',
                    example='BTCUSDT',
                ),
                'exchange': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Exchange associated with the alert',
                    example='BINANCE',
                ),
                'time': openapi.Schema(
                    type=openapi.FORMAT_DATETIME,
                    description='Time the alert was generated',
                    example='2024-05-30T11:25:53Z',
                ),
                'interval': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Time interval associated with the alert',
                    example='30',
                ),
                'size': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Size associated with the alert',
                    example='0.00015',
                ),
                'side': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Side associated with the alert (e.g., BUY or SELL)',
                    example='BUY',
                ),
                'price': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Price in USDT of the alert',
                    example='58226.21',
                ),
                'order_id': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Order ID associated with the alert',
                    example='BFP1',
                ),
                'market_position': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Market position',
                    example='0.00363',
                ),
                'market_prev_position': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Previous market position',
                    example='0.00338',
                ),
                'type': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Type of alert',
                    example='MARKET',
                ),
            },
        ),
        responses={
            201: 'Webhook successfully processed and sent to exchange',
            400: 'Invalid payload, or order refused by the exchange',
            409: 'Repeated order_id that is not retryable, or a lost race',
            500: 'Internal Server Error',
            504: 'Order outcome unknown; reconcile before resubmitting',
        },
        operation_id='Receive Webhook',
    )
    def post(self, request: Request) -> Response:
        """Validate an incoming TradingView alert and execute it on Binance.

        Only 'BINANCE' is currently a supported exchange (enforced by the
        serializer); routing to additional exchanges is not implemented yet.

        Args:
            request: The incoming DRF request carrying the alert payload.

        Returns:
            201 with the Binance response on success; 400 on an invalid payload
            or a refused order; 409 on a repeated `order_id` that is not
            retryable, or when a concurrent request won the race for it; 504
            when the order may have executed; 500 on an unexpected failure.
        """
        # A repeated order_id is usually TradingView redelivering an alert it
        # already sent, and refusing it is what stops a second real order. It
        # is also what a legitimate retry looks like after the exchange refused
        # the first attempt — and until Sprint #003 both were refused alike, so
        # a trade Binance rejected could never be placed at all.
        existing = _find_alert(request.data.get('order_id'))
        if existing and existing.execution_status != Webhook.ExecutionStatus.REJECTED:
            logger.warning(
                'Duplicate order_id rejected: %s (status=%s)',
                existing.order_id,
                existing.execution_status,
            )
            return Response(
                {
                    'error': 'This order_id has already been processed.',
                    'execution_status': existing.execution_status,
                },
                status=status.HTTP_409_CONFLICT,
            )

        # Retry of a provably unexecuted order reuses the row rather than
        # creating a second record of one alert.
        serializer = (
            WebhookSerializer(existing, data=request.data)
            if existing
            else WebhookSerializer(data=request.data)
        )
        if not serializer.is_valid():
            logger.error('Invalid webhook payload: %s', serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            webhook = _persist_alert(serializer, existing)
        except IntegrityError:
            webhook = None
        if webhook is None:
            # Two concurrent requests both passed the check above. For a new
            # alert the UNIQUE constraint stops the loser; for a retry, the
            # conditional claim does.
            logger.warning(
                'Duplicate order_id rejected in a race: %s',
                serializer.validated_data['order_id'],
            )
            return Response(
                {'error': 'This order_id has already been processed.'},
                status=status.HTTP_409_CONFLICT,
            )

        try:
            response = binance_service.execute_order(
                symbol=serializer.data.get('symbol'),
                side=serializer.data.get('side'),
                order_type=serializer.data.get('type'),
                quantity=serializer.data.get('size'),
            )
        # API boundary: never leak a 500 traceback, always log + respond JSON.
        except Exception as e:  # noqa: BLE001
            return _failed_order_response(webhook, e)

        recorded = _record_outcome(webhook, Webhook.ExecutionStatus.EXECUTED)
        message = ORDER_ACCEPTED if recorded else ORDER_ACCEPTED_UNRECORDED
        return Response(
            {'message': message, 'exchange_response': response},
            status=status.HTTP_201_CREATED,
        )
