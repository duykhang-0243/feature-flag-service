import base64
import hashlib
import json
import logging
import os
import re
import time
from functools import lru_cache

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.INFO)
KEY = re.compile(r"[a-z][a-z0-9_-]{0,63}")


def decide(flag, subject, groups):
    if not flag["enabled"]:
        return False, "GLOBAL_OFF"
    if subject in flag["userRules"]:
        return flag["userRules"][subject], "USER_OVERRIDE"
    for rule in flag["groupRules"]:
        if rule["group"] in groups:
            return rule["value"], "GROUP_MATCH"
    if flag["rolloutPercentage"] is not None:
        data = json.dumps([flag["flagKey"], subject], separators=(",", ":"), ensure_ascii=False)
        bucket = int.from_bytes(hashlib.sha256(data.encode()).digest()[:4], "big") % 100
        return bucket < flag["rolloutPercentage"], "ROLLOUT"
    return flag["defaultValue"], "DEFAULT"


@lru_cache(maxsize=1)
def table():
    import boto3
    return boto3.resource("dynamodb").Table(os.environ["FLAGS_TABLE"])


def response(status, body):
    return {"statusCode": status, "headers": {"content-type": "application/json",
            "cache-control": "no-store"}, "body": json.dumps(body)}


def handler(event, context):
    started = time.monotonic()
    request = event.get("requestContext", {})
    request_id = request.get("requestId", context.aws_request_id)
    key = reason = version = None
    status = 500

    def error(http_status, code, message):
        nonlocal status
        status = http_status
        return response(status, {"code": code, "message": message, "requestId": request_id})

    try:
        iam = request.get("authorizer", {}).get("iam", {})
        if not iam.get("userArn") or not iam.get("accountId"):
            return error(401, "UNAUTHENTICATED", "IAM identity required")
        # The lab maps authenticated principals in its account to a single demo profile.
        if iam["accountId"] != os.environ["LAB_ACCOUNT_ID"]:
            return error(403, "FORBIDDEN", "Caller outside lab account")
        try:
            body = event.get("body") or ""
            if event.get("isBase64Encoded"):
                body = base64.b64decode(body, validate=True).decode()
            data = json.loads(body)
            if (not isinstance(data, dict) or data.keys() != {"flagKey"}
                    or not isinstance(data["flagKey"], str) or not KEY.fullmatch(data["flagKey"])):
                raise ValueError("Invalid input")
        except (ValueError, TypeError):
            return error(400, "INVALID_INPUT", "Expected one valid flagKey")
        key = data["flagKey"]
        flag = table().get_item(Key={"flagKey": key}, ConsistentRead=True).get("Item")
        if flag is None:
            return error(404, "NOT_FOUND", "Flag not found")
        profile = {"subject": "tester01", "groups": ["vip"]}
        enabled, reason = decide(flag, profile["subject"], set(profile["groups"]))
        version = int(flag["version"])
        status = 200
        return response(status, {"flagKey": key, "enabled": enabled, "reason": reason,
                                 "version": version, "ttlSeconds": 30})
    except (KeyError, ValueError, TypeError):
        return error(500, "INTERNAL_ERROR", "Invalid stored configuration or runtime settings")
    except Exception as exc:
        LOGGER.warning("Evaluation dependency failed (%s)", type(exc).__name__)
        return error(503, "SERVICE_UNAVAILABLE", "Flag storage unavailable")
    finally:
        LOGGER.info(json.dumps({"requestId": request_id, "flagKey": key, "version": version,
                    "reason": reason, "status": status,
                    "latencyMs": round((time.monotonic() - started) * 1000)}))
