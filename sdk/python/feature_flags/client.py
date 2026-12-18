"""Small server-side Python client using AWS IAM SigV4 authentication."""

import json
import re
import time
from copy import deepcopy
from urllib.parse import urlparse

from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.httpsession import URLLib3Session

_FLAG_KEY = re.compile(r"[a-z][a-z0-9_-]{0,63}\Z")
_MAX_TTL_SECONDS = 30


class FeatureFlagClient:
    """Evaluate feature flags from a trusted Python environment.

    The caller must use credentials from an IAM role or AWS session and must
    never expose this client or its credentials to browser code. The current
    lab backend maps the authenticated principal to a fixed server-side test
    profile, so the cache is keyed by flag key only.
    """

    def __init__(self, endpoint, region="us-east-1", session=None,
                 ttl_seconds=30, timeout_seconds=2, http_session=None):
        parsed = urlparse(endpoint)
        if (parsed.scheme != "https" or not parsed.netloc or parsed.path not in ("", "/")
                or parsed.query or parsed.fragment or parsed.username or parsed.password):
            raise ValueError("endpoint must be an HTTPS API base URL")
        if not isinstance(region, str) or not region:
            raise ValueError("region is required")
        if type(ttl_seconds) not in (int, float) or ttl_seconds < 0:
            raise ValueError("ttl_seconds must be a non-negative number")
        if type(timeout_seconds) not in (int, float) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")

        if session is None:
            import boto3
            session = boto3.Session(region_name=region)
        self._session = session
        self._endpoint = endpoint.rstrip("/")
        self._region = region
        self._ttl = min(float(ttl_seconds), _MAX_TTL_SECONDS)
        self._http = http_session or URLLib3Session(timeout=timeout_seconds)
        self._cache = {}

    def evaluate(self, flag_key):
        """Return a decision dictionary; use disabled fallback on API failure.

        Successful decisions are cached for at most 30 seconds. Failures and
        malformed responses are not cached so the next call can retry.
        """
        if not isinstance(flag_key, str) or not _FLAG_KEY.fullmatch(flag_key):
            return self._fallback(flag_key if isinstance(flag_key, str) else None)

        now = time.monotonic()
        cached = self._cache.get(flag_key)
        if cached and now < cached[0]:
            return deepcopy(cached[1])
        self._cache.pop(flag_key, None)

        try:
            request = AWSRequest(
                method="POST",
                url=f"{self._endpoint}/evaluate",
                data=json.dumps({"flagKey": flag_key}, separators=(",", ":")),
                headers={"content-type": "application/json"},
            )
            credentials = self._session.get_credentials()
            if credentials is None:
                return self._fallback(flag_key)
            SigV4Auth(credentials.get_frozen_credentials(), "execute-api", self._region).add_auth(request)
            response = self._http.send(request.prepare())
            if response.status_code != 200:
                return self._fallback(flag_key)
            decision = json.loads(response.text)
            if (not isinstance(decision, dict) or decision.get("flagKey") != flag_key
                    or not isinstance(decision.get("enabled"), bool)):
                return self._fallback(flag_key)
            if self._ttl:
                self._cache[flag_key] = (time.monotonic() + self._ttl, deepcopy(decision))
            return decision
        except Exception:
            return self._fallback(flag_key)

    def clear_cache(self, flag_key=None):
        """Clear one cached decision or the entire local cache."""
        if flag_key is None:
            self._cache.clear()
        else:
            self._cache.pop(flag_key, None)

    @staticmethod
    def _fallback(flag_key):
        return {"flagKey": flag_key, "enabled": False, "reason": "FALLBACK",
                "version": None, "ttlSeconds": 0}
