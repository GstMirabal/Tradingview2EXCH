"""Regression tests for the defects fixed in Sprint #005.

Each was observed to fail, by assertion, against the code it repairs. The two
classes at the end guard behaviour that already worked: they were observed to
fail against a copy with that behaviour removed.
"""

from typing import Any
from unittest.mock import patch

import requests
from binance.error import ClientError, ServerError
from django.core.cache import cache
from django.db import OperationalError, connection
from django.test import TestCase, TransactionTestCase
from rest_framework.validators import UniqueValidator

from apps.Webhook_Receiver import views
from apps.Webhook_Receiver.models import Webhook

URL = '/webhook-receiver/webhook/'
PASSPHRASE_CONFIG = {'django_settings': {'WEBHOOK_PASSPHRASE': 'test-passphrase'}}
STATUS = Webhook.ExecutionStatus

PAYLOAD = {
    'passphrase': 'test-passphrase',
    'symbol': 'BTCUSDT',
    'exchange': 'BINANCE',
    'time': '2026-12-01T10:00:00Z',
    'interval': '30',
    'size': '0.001',
    'side': 'BUY',
    'price': '58000.0',
    'order_id': 'ALERT-5',
    'market_position': '0.01',
    'market_prev_position': '0.0',
    'type': 'MARKET',
}


class WebhookPostMixin:
    """Post alerts with the exchange service mocked."""

    def setUp(self) -> None:
        """Patch the passphrase and the exchange service for the whole test."""
        super().setUp()
        # Throttle counters live in the cache and outlive a test case, so these
        # posts would exhaust the quota of whichever test runs next.
        cache.clear()
        self.addCleanup(cache.clear)
        for target, replacement in (
            ('apps.core.permissions.config', PASSPHRASE_CONFIG),
            ('apps.Webhook_Receiver.views.binance_service', None),
        ):
            patcher = patch(target, replacement) if replacement else patch(target)
            mocked = patcher.start()
            self.addCleanup(patcher.stop)
        self.execute_order = mocked.execute_order
        self.execute_order.return_value = {'orderId': 1, 'status': 'FILLED'}
        self.client.raise_request_exception = False

    def _post(self, **overrides: Any) -> Any:  # noqa: ANN401
        return self.client.post(
            URL, {**PAYLOAD, **overrides}, content_type='application/json'
        )

    def _status(self) -> str:
        return Webhook.objects.get(order_id=PAYLOAD['order_id']).execution_status


class RetryClaimTests(WebhookPostMixin, TestCase):
    """A rejected alert is retried by exactly one request."""

    def setUp(self) -> None:
        """Leave one alert REJECTED, which is the only retryable status."""
        super().setUp()
        self.execute_order.side_effect = ClientError(400, -1013, 'LOT_SIZE', None)
        self._post()
        self.execute_order.reset_mock(side_effect=True)
        self.assertEqual(self._status(), STATUS.REJECTED)

    def test_concurrent_retry_places_one_order(self) -> None:
        """Two retries that both read REJECTED must not both reach the exchange.

        The second retry runs to completion inside the first one's validation,
        after the first has read the row: the interleaving two workers produce.
        """
        real_is_valid = views.WebhookSerializer.is_valid
        inner_statuses: list[int] = []

        def interleave(serializer: Any, **kwargs: Any) -> bool:  # noqa: ANN401
            if not inner_statuses:
                inner_statuses.append(0)
                inner_statuses[0] = self._post().status_code
            return real_is_valid(serializer, **kwargs)

        with patch.object(views.WebhookSerializer, 'is_valid', interleave):
            outer = self._post()

        self.assertEqual(self.execute_order.call_count, 1)
        self.assertEqual((inner_statuses[0], outer.status_code), (201, 409))
        self.assertEqual(self._status(), STATUS.EXECUTED)

    def test_invalid_retry_stays_retryable(self) -> None:
        """A malformed retry must not consume the claim."""
        self.assertEqual(self._post(size='not-a-number').status_code, 400)
        self.assertEqual(self._status(), STATUS.REJECTED)

    def test_failed_save_releases_the_claim(self) -> None:
        """No order was sent, so the alert must remain retryable."""
        with patch.object(
            views.WebhookSerializer, 'save', side_effect=OperationalError('locked')
        ):
            self.assertEqual(self._post().status_code, 500)
        self.execute_order.assert_not_called()
        self.assertEqual(self._status(), STATUS.REJECTED)


class UnknownOutcomeTests(WebhookPostMixin, TestCase):
    """An order that may have executed is never reported as refused."""

    def test_undetermined_client_error_blocks_the_retry(self) -> None:
        """Binance's own timeout arrives as a ClientError, like a refusal."""
        self.execute_order.side_effect = ClientError(
            400, -1007, 'Timeout waiting for response from backend server.', None
        )
        self.assertEqual(self._post().status_code, 504)
        self.assertEqual(self._status(), STATUS.UNKNOWN)

        self.execute_order.reset_mock(side_effect=True)
        self.assertEqual(self._post().status_code, 409)
        self.execute_order.assert_not_called()

    def test_lost_response_answers_504(self) -> None:
        """A timeout or a 5xx is undetermined too, and says so to the caller."""
        for index, error in enumerate(
            (requests.ReadTimeout('no answer'), ServerError(503, 'unavailable'))
        ):
            with self.subTest(error=repr(error)):
                self.execute_order.side_effect = error
                response = self._post(order_id=f'LOST-{index}')
                self.assertEqual(response.status_code, 504)
                self.assertIn('reconcile', response.json()['error'])


class UnrecordedOutcomeTests(WebhookPostMixin, TestCase):
    """The caller learns the outcome even when the database cannot store it."""

    def _post_with_unwritable_status(self) -> Any:  # noqa: ANN401
        """Post an alert whose status can no longer be saved after the call."""

        def lose_the_database(**_: Any) -> Any:  # noqa: ANN401
            patcher = patch.object(
                Webhook, 'save', side_effect=OperationalError('database is locked')
            )
            patcher.start()
            self.addCleanup(patcher.stop)
            if self.failure:
                raise self.failure
            return {'orderId': 1, 'status': 'FILLED'}

        self.execute_order.side_effect = lose_the_database
        return self._post()

    def test_accepted_order_is_still_reported_as_accepted(self) -> None:
        """A 500 here would suggest that no order exists."""
        self.failure = None
        response = self._post_with_unwritable_status()
        self.assertEqual(response.status_code, 201)
        self.assertIn('could not be recorded', response.json()['message'])
        self.assertEqual(self._status(), STATUS.PENDING)

    def test_unknown_outcome_still_asks_to_reconcile(self) -> None:
        """The reconciliation message must survive the failed save."""
        self.failure = requests.ReadTimeout('no answer')
        with self.assertLogs('project', 'ERROR') as logs:
            response = self._post_with_unwritable_status()
        self.assertEqual(response.status_code, 504)
        self.assertIn('manual reconciliation', ' '.join(logs.output))


class OrderIdLookupTests(WebhookPostMixin, TestCase):
    """`order_id` is looked up in the form it is stored."""

    def test_unstorable_order_id_is_a_bad_request(self) -> None:
        """A lone surrogate is valid JSON that no database query can carry."""
        self.assertEqual(self._post(order_id='\ud800').status_code, 400)
        self.execute_order.assert_not_called()

    def test_padded_order_id_is_the_same_alert(self) -> None:
        """The serializer trims the value, so the lookup must trim it too."""
        self.assertEqual(self._post().status_code, 201)
        self.assertEqual(self._post(order_id=' ALERT-5 ').status_code, 409)
        self.assertEqual(self.execute_order.call_count, 1)


class ExchangeCallTransactionTests(WebhookPostMixin, TransactionTestCase):
    """The alert is committed before the exchange is called."""

    def test_exchange_is_called_outside_any_transaction(self) -> None:
        """Otherwise a worker killed mid-call would roll back the PENDING row."""
        in_transaction = []

        def record(**_: Any) -> dict:  # noqa: ANN401
            in_transaction.append(connection.in_atomic_block)
            return {'orderId': 1, 'status': 'FILLED'}

        self.execute_order.side_effect = record
        self.assertEqual(self._post().status_code, 201)
        self.assertEqual(in_transaction, [False])


class NewAlertRaceTests(WebhookPostMixin, TestCase):
    """Of two simultaneous alerts with one `order_id`, one is refused."""

    def test_loser_at_the_database_gets_409(self) -> None:
        """The rival is stored after both the lookup and the validation."""
        self._post()
        self.execute_order.reset_mock()
        with (
            patch.object(views, '_find_alert', return_value=None),
            patch.object(UniqueValidator, '__call__', return_value=None),
        ):
            response = self._post()
        self.assertEqual(response.status_code, 409)
        self.execute_order.assert_not_called()
