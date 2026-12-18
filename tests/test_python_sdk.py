import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

from botocore.credentials import Credentials

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk" / "python"))
from feature_flags import FeatureFlagClient


class PythonSdkTests(unittest.TestCase):
    def setUp(self):
        self.http = Mock()
        self.http.send.return_value = Mock(
            status_code=200,
            text=json.dumps({"flagKey": "new_cart", "enabled": True,
                             "reason": "DEFAULT", "version": 1, "ttlSeconds": 30}),
        )
        self.session = Mock()
        self.session.get_credentials.return_value = Credentials("test-access", "test-secret")
        self.client = FeatureFlagClient(
            "https://example.execute-api.us-east-1.amazonaws.com",
            session=self.session,
            http_session=self.http,
        )

    def test_evaluate_signs_request_and_caches_success(self):
        first = self.client.evaluate("new_cart")
        second = self.client.evaluate("new_cart")

        self.assertTrue(first["enabled"])
        self.assertEqual(first, second)
        self.assertEqual(self.http.send.call_count, 1)
        request = self.http.send.call_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertIn("AWS4-HMAC-SHA256", request.headers["Authorization"])

    def test_http_failure_uses_fallback_and_is_not_cached(self):
        self.http.send.return_value = Mock(status_code=403, text="")

        self.assertEqual(self.client.evaluate("new_cart")["reason"], "FALLBACK")
        self.assertEqual(self.client.evaluate("new_cart")["reason"], "FALLBACK")
        self.assertEqual(self.http.send.call_count, 2)

    def test_malformed_response_uses_fallback(self):
        self.http.send.return_value = Mock(status_code=200, text='{"enabled":"yes"}')

        result = self.client.evaluate("new_cart")

        self.assertFalse(result["enabled"])
        self.assertEqual(result["reason"], "FALLBACK")

    def test_invalid_key_does_not_send_request(self):
        result = self.client.evaluate("Not a flag key")

        self.assertFalse(result["enabled"])
        self.assertEqual(result["reason"], "FALLBACK")
        self.http.send.assert_not_called()

    def test_clear_cache_forces_a_new_request(self):
        self.client.evaluate("new_cart")
        self.client.clear_cache("new_cart")
        self.client.evaluate("new_cart")

        self.assertEqual(self.http.send.call_count, 2)


if __name__ == "__main__":
    unittest.main()
