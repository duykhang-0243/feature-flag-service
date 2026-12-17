import base64
import hashlib
import json
import logging
import os
import re
import time
from datetime import datetime, timezone
from decimal import Decimal
from functools import lru_cache

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.INFO)
KEY = re.compile(r"[a-z][a-z0-9_-]{0,63}")
SUBJECT = re.compile(r"[A-Za-z0-9._:@-]{1,128}")
CONFIG_KEYS = {"enabled", "userRules", "groupRules", "rolloutPercentage", "defaultValue"}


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


def response(status, body=None, headers=None):
    output_headers = {"content-type": "application/json", "cache-control": "no-store"}
    output_headers.update(headers or {})
    return {"statusCode": status, "headers": output_headers,
            "body": "" if body is None else json.dumps(body, default=json_default)}


def json_default(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def validate_config(data, create=False):
    expected = CONFIG_KEYS | ({"flagKey"} if create else set())
    if not isinstance(data, dict) or set(data) != expected:
        raise ValueError("Unexpected configuration fields")
    if create and (not isinstance(data["flagKey"], str) or not KEY.fullmatch(data["flagKey"])):
        raise ValueError("Invalid flagKey")
    if not isinstance(data["enabled"], bool) or not isinstance(data["defaultValue"], bool):
        raise ValueError("enabled and defaultValue must be boolean")
    users = data["userRules"]
    if not isinstance(users, dict) or len(users) > 100:
        raise ValueError("userRules must contain at most 100 entries")
    if any(not isinstance(k, str) or not SUBJECT.fullmatch(k) or not isinstance(v, bool)
           for k, v in users.items()):
        raise ValueError("Invalid user rule")
    groups = data["groupRules"]
    if not isinstance(groups, list) or len(groups) > 20:
        raise ValueError("groupRules must contain at most 20 entries")
    seen = set()
    for rule in groups:
        if (not isinstance(rule, dict) or set(rule) != {"group", "value"}
                or not isinstance(rule["group"], str) or not 1 <= len(rule["group"]) <= 128
                or not isinstance(rule["value"], bool) or rule["group"] in seen):
            raise ValueError("Invalid or duplicate group rule")
        seen.add(rule["group"])
    rollout = data["rolloutPercentage"]
    if rollout is not None and (type(rollout) is not int or not 0 <= rollout <= 100):
        raise ValueError("rolloutPercentage must be null or an integer from 0 to 100")
    config = {key: data[key] for key in CONFIG_KEYS}
    if create:
        config["flagKey"] = data["flagKey"]
    return config


def parse_body(event):
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw, validate=True).decode("utf-8")
    return json.loads(raw)


def authenticate(event):
    iam = event.get("requestContext", {}).get("authorizer", {}).get("iam", {})
    if not iam.get("userArn") or not iam.get("accountId"):
        return 401
    if iam["accountId"] != os.environ["LAB_ACCOUNT_ID"]:
        return 403
    return 0


def flag_response(status, flag):
    return response(status, flag, {"etag": f'"{flag["version"]}"'})


def manage(event, method, path, query):
    path_parameters = event.get("pathParameters") or {}
    key = path_parameters.get("flagKey")
    if not key and path.startswith("/flags/"):
        key = path.rsplit("/", 1)[-1]
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    if method == "POST" and path == "/flags":
        data = validate_config(parse_body(event), create=True)
        now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        item = {**data, "version": 1, "createdAt": now, "updatedAt": now}
        try:
            table().put_item(Item=item, ConditionExpression="attribute_not_exists(flagKey)")
        except Exception as exc:
            if getattr(exc, "response", {}).get("Error", {}).get("Code") == "ConditionalCheckFailedException":
                return response(409, {"code": "CONFLICT", "message": "Flag already exists"})
            raise
        return flag_response(201, item)
    if method == "GET" and path == "/flags":
        raw_limit = query.get("limit", "20")
        if not raw_limit.isdigit() or not 1 <= int(raw_limit) <= 50:
            raise ValueError("limit must be an integer from 1 to 50")
        args = {"Limit": int(raw_limit)}
        cursor = query.get("cursor")
        if cursor:
            try:
                args["ExclusiveStartKey"] = json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))
            except (ValueError, TypeError, json.JSONDecodeError):
                raise ValueError("Invalid cursor")
        page = table().scan(**args)
        next_key = page.get("LastEvaluatedKey")
        next_cursor = (base64.urlsafe_b64encode(json.dumps(next_key).encode()).decode().rstrip("=")
                       if next_key else None)
        return response(200, {"items": page.get("Items", []), "nextCursor": next_cursor})
    if not isinstance(key, str) or not KEY.fullmatch(key):
        raise ValueError("Invalid flagKey")
    if method == "GET" and path.startswith("/flags/"):
        item = table().get_item(Key={"flagKey": key}, ConsistentRead=True).get("Item")
        return flag_response(200, item) if item else response(404, {"code": "NOT_FOUND", "message": "Flag not found"})
    if method in {"PUT", "DELETE"} and path.startswith("/flags/"):
        match = re.fullmatch(r'"([1-9][0-9]*)"', headers.get("if-match", ""))
        if not match:
            return response(428, {"code": "PRECONDITION_REQUIRED", "message": "If-Match version is required"})
        version = int(match.group(1))
        try:
            table().delete_item(Key={"flagKey": key},
                                ConditionExpression="attribute_exists(flagKey) AND #version = :version",
                                ExpressionAttributeNames={"#version": "version"},
                                ExpressionAttributeValues={":version": version}) if method == "DELETE" else None
            if method == "DELETE":
                return response(204)
            config = validate_config(parse_body(event))
            now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            values = {f":{name}": value for name, value in config.items()}
            values.update({":next": version + 1, ":now": now, ":version": version})
            names = {f"#{name}": name for name in config}
            names["#version"] = "version"
            names["#updatedAt"] = "updatedAt"
            result = table().update_item(
                Key={"flagKey": key},
                UpdateExpression="SET " + ", ".join(f"#{name} = :{name}" for name in config)
                + ", #version = :next, #updatedAt = :now",
                ConditionExpression="attribute_exists(flagKey) AND #version = :version",
                ExpressionAttributeNames=names, ExpressionAttributeValues=values,
                ReturnValues="ALL_NEW")
            return flag_response(200, result["Attributes"])
        except Exception as exc:
            if getattr(exc, "response", {}).get("Error", {}).get("Code") == "ConditionalCheckFailedException":
                existing = table().get_item(Key={"flagKey": key}, ConsistentRead=True).get("Item")
                if not existing:
                    return response(404, {"code": "NOT_FOUND", "message": "Flag not found"})
                return response(412, {"code": "VERSION_CONFLICT", "message": "Flag version has changed"})
            raise
    return response(404, {"code": "NOT_FOUND", "message": "Route not found"})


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
        auth_status = authenticate(event)
        if auth_status:
            return error(auth_status, "UNAUTHENTICATED" if auth_status == 401 else "FORBIDDEN",
                         "IAM identity required" if auth_status == 401 else "Caller outside lab account")
        route = request.get("http", {})
        method = route.get("method", "POST")
        path = event.get("rawPath", route.get("path", "/evaluate"))
        if path == "/evaluate":
            data = parse_body(event)
            if (not isinstance(data, dict) or set(data) != {"flagKey"} or not isinstance(data["flagKey"], str)
                    or not KEY.fullmatch(data["flagKey"])):
                raise ValueError("Expected one valid flagKey")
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
        result = manage(event, method, path, event.get("queryStringParameters") or {})
        status = result["statusCode"]
        return result
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        return error(400, "INVALID_INPUT", "Invalid request or stored configuration")
    except Exception as exc:
        aws_error = getattr(exc, "response", {}).get("Error", {})
        code = aws_error.get("Code", "unknown")
        message = aws_error.get("Message", "")[:200]
        LOGGER.warning("Request dependency failed (%s, AWS code=%s, detail=%s)",
                       type(exc).__name__, code, message)
        return error(503, "SERVICE_UNAVAILABLE", "Flag storage unavailable")
    finally:
        LOGGER.info(json.dumps({"requestId": request_id, "flagKey": key, "version": version,
                    "reason": reason, "status": status,
                    "latencyMs": round((time.monotonic() - started) * 1000)}))
