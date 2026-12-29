import logging
from typing import Any

import requests
from binance.error import ClientError, ServerError
from binance.spot import Spot as BinanceClient
from django.conf import settings

from config.settings import config

logger = logging.getLogger('project')

# Binance documents these codes as "execution status unknown": -1000 UNKNOWN,
# -1006 UNEXPECTED_RESP and -1007 TIMEOUT. The SDK raises them as ClientError
# whenever they arrive with a 4xx status, exactly like an outright refusal.
UNKNOWN_OUTCOME_CODES = frozenset({-1000, -1006, -1007})
HTTP_REQUEST_TIMEOUT = 408

# Seconds to wait for each address tried and for the answer; the SDK waits forever
# by default. The worker timeout in entrypoint.sh must exceed the sum, or the
# worker is killed before the failure is recorded.
REQUEST_TIMEOUT_SECONDS = 10

UNKNOWN_OUTCOME_MESSAGE = 'Order outcome unknown; reconcile before resubmitting.'


def outcome_is_unknown(error: Exception) -> bool:
    """Tell whether a failed order call leaves the order's fate undetermined.

    Resending an order whose first attempt may have executed risks a second
    real order, so callers must not report such a failure as a refusal.

    Args:
        error: The exception raised by the exchange call.

    Returns:
        True when the order may have executed despite the error.
    """
    if isinstance(error, ClientError):
        return (
            error.error_code in UNKNOWN_OUTCOME_CODES
            or error.status_code == HTTP_REQUEST_TIMEOUT
        )
    return isinstance(error, (ServerError, requests.RequestException))


class BinanceService:
    """Encapsulates all logic for interacting with the Binance API.

    Provides lazy client initialization and handling for both test and real orders.
    """

    def __init__(self) -> None:
        """Read Binance credentials from configuration without connecting yet."""
        self._client: BinanceClient | None = None
        self.api_key: str | None = config['binance'].get('API_KEY')
        self.api_secret: str | None = config['binance'].get('API_SECRET')
        self.base_url = 'https://api1.binance.com'

    @property
    def client(self) -> BinanceClient:
        """Lazily initialize and return the Binance SDK client.

        Returns:
            The connected Binance SDK client instance.

        Raises:
            ValueError: If the API key/secret are not configured.
        """
        if self._client is None:
            if not self.api_key or not self.api_secret:
                logger.error('Binance API credentials missing.')
                raise ValueError('Binance API credentials missing.')
            self._client = BinanceClient(
                self.api_key,
                self.api_secret,
                base_url=self.base_url,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        return self._client

    def execute_order(
        self, symbol: str, side: str, order_type: str, quantity: str
    ) -> dict[str, Any]:
        """Execute a buy or sell order on Binance.

        Places a real order only when `settings.BINANCE_LIVE_TRADING` is true;
        otherwise validates it with `new_order_test`, which never executes.

        Args:
            symbol: The trading pair symbol (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            order_type: The Binance order type (e.g. 'MARKET').
            quantity: The order quantity.

        Returns:
            The raw response from the Binance API.

        Raises:
            ClientError: If Binance rejects the order.
            Exception: For any other unexpected failure.
        """
        try:
            params = {
                'symbol': symbol.upper(),
                'side': side.upper(),
                'type': order_type.upper(),
                'quantity': quantity,
            }

            logger.info('Executing order with params: %s', params)

            if settings.BINANCE_LIVE_TRADING:
                logger.info('Live trading enabled: executing a REAL order.')
                response = self.client.new_order(**params)
            else:
                logger.info(
                    'Live trading disabled: validating with new_order_test, '
                    'no capital moves.'
                )
                response = self.client.new_order_test(**params)

            logger.info('Order completed: %s', response)
            return response
        except ClientError as e:
            logger.error(
                'Binance Client Error: %s (Code: %s)', e.error_message, e.error_code
            )
            raise
        except Exception:
            logger.exception('Unexpected error in BinanceService')
            raise

    def get_system_status(self) -> dict[str, Any] | None:
        """Check the Binance system status.

        Returns:
            The system status payload, or None if the check failed.
        """
        try:
            return self.client.system_status()
        # Fault boundary: any failure means "the check failed" to the caller.
        except Exception:  # noqa: BLE001
            logger.exception('Error checking system status')
            return None

    def get_user_assets(self) -> dict[str, Any] | None:
        """Retrieve the authenticated account's asset balances.

        Returns:
            The user asset payload, or None if the request failed.
        """
        try:
            return self.client.user_asset()
        # Fault boundary: any failure means "the check failed" to the caller.
        except Exception:  # noqa: BLE001
            logger.exception('Error getting user assets')
            return None


# Module-level singleton: credentials are read once at import time, so a
# credential rotation requires restarting the process to take effect.
binance_service = BinanceService()
