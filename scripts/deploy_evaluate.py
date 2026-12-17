"""Run in an authenticated Learner Lab shell with boto3 installed."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.httpsession import URLLib3Session
from botocore.exceptions import ClientError

ROOT = Path(__file__).resolve().parents[1]
REGION = "us-east-1"
NAME = "feature-flags-dev"
FUNCTION = "feature-flags-dev-evaluate"
API = "feature-flags-dev-evaluation"
TAGS = {"Project": "FeatureFlagService", "Owner": "24110243", "Environment": "dev"}


def missing(call, *codes, **kwargs):
    try:
        return call(**kwargs)
    except ClientError as exc:
        if exc.response["Error"]["Code"] not in codes:
            raise
        return None


def deploy(session, account):
    db = session.resource("dynamodb")
    table = db.Table(NAME)
    if not missing(table.meta.client.describe_table, "ResourceNotFoundException", TableName=NAME):
        table = db.create_table(
            TableName=NAME, BillingMode="PAY_PER_REQUEST",
            AttributeDefinitions=[{"AttributeName": "flagKey", "AttributeType": "S"}],
            KeySchema=[{"AttributeName": "flagKey", "KeyType": "HASH"}],
            Tags=[{"Key": key, "Value": value} for key, value in TAGS.items()],
        )
    table.wait_until_exists()
    assert table.key_schema == [{"AttributeName": "flagKey", "KeyType": "HASH"}]
    items = json.loads((ROOT / "docs/database-design/sample-feature-flags.json").read_text())
    for item in items:
        missing(table.put_item, "ConditionalCheckFailedException", Item=item,
                ConditionExpression="attribute_not_exists(flagKey)")
    print("DynamoDB existing or seeded:", NAME, flush=True)

    client = session.client("lambda")
    role = f"arn:aws:iam::{account}:role/LabRole"
    environment = {"Variables": {"FLAGS_TABLE": NAME, "LAB_ACCOUNT_ID": account}}
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.write(ROOT / "backend/lambda/evaluation.py", "evaluation.py")
    if missing(client.get_function, "ResourceNotFoundException", FunctionName=FUNCTION):
        client.update_function_configuration(FunctionName=FUNCTION, Role=role, Environment=environment,
                                             Runtime="python3.12", Handler="evaluation.handler")
        client.get_waiter("function_updated_v2").wait(FunctionName=FUNCTION)
        client.update_function_code(FunctionName=FUNCTION, ZipFile=archive.getvalue())
        client.get_waiter("function_updated_v2").wait(FunctionName=FUNCTION)
    else:
        client.create_function(FunctionName=FUNCTION, Runtime="python3.12", Role=role,
                               Handler="evaluation.handler", Code={"ZipFile": archive.getvalue()},
                               Environment=environment, Timeout=10, Tags=TAGS)
        client.get_waiter("function_active_v2").wait(FunctionName=FUNCTION)
    config = client.get_function_configuration(FunctionName=FUNCTION)
    assert config["Role"] == role
    print("Lambda execution role verified:", config["Role"], flush=True)

    event = {"body": '{"flagKey":"new_cart"}', "requestContext": {
        "requestId": "direct-role-probe", "authorizer": {"iam": {
            "accountId": account, "userArn": "direct-test-fixture"}}}}
    result = client.invoke(FunctionName=FUNCTION, Payload=json.dumps(event).encode())
    result_body = json.load(result["Payload"])
    print("Lambda direct evaluation:", json.dumps(result_body), flush=True)
    assert result_body.get("statusCode") == 200, "Lambda could not evaluate DynamoDB record"

    gateway = session.client("apigatewayv2")
    apis = [api for page in gateway.get_paginator("get_apis").paginate()
            for api in page["Items"] if api["Name"] == API]
    if len(apis) > 1:
        raise RuntimeError("Multiple APIs have the deployment name")
    api = apis[0] if apis else gateway.create_api(Name=API, ProtocolType="HTTP", Tags=TAGS)
    api_id = api["ApiId"]
    routes = gateway.get_routes(ApiId=api_id).get("Items", [])
    route_keys = ["POST /evaluate", "POST /flags", "GET /flags", "GET /flags/{flagKey}",
                  "PUT /flags/{flagKey}", "DELETE /flags/{flagKey}"]
    evaluate_route = next((entry for entry in routes if entry["RouteKey"] == "POST /evaluate"), None)
    options = {"ApiId": api_id, "IntegrationType": "AWS_PROXY", "IntegrationMethod": "POST",
               "IntegrationUri": config["FunctionArn"], "PayloadFormatVersion": "2.0"}
    if evaluate_route and evaluate_route.get("Target", "").startswith("integrations/"):
        integration_id = evaluate_route["Target"].split("/")[1]
        gateway.update_integration(IntegrationId=integration_id, **options)
    else:
        integration_id = gateway.create_integration(**options)["IntegrationId"]
    route_options = {"ApiId": api_id, "Target": f"integrations/{integration_id}",
                     "AuthorizationType": "AWS_IAM"}
    for route_key in route_keys:
        route = next((entry for entry in routes if entry["RouteKey"] == route_key), None)
        if route:
            gateway.update_route(RouteId=route["RouteId"], **route_options)
        else:
            gateway.create_route(RouteKey=route_key, **route_options)
        method, path = route_key.split(" ", 1)
        statement = f"route-{api_id}-{method.lower()}-{hashlib.sha1(path.encode()).hexdigest()[:10]}"
        missing(client.add_permission, "ResourceConflictException", FunctionName=FUNCTION,
                StatementId=statement, Action="lambda:InvokeFunction",
                Principal="apigateway.amazonaws.com",
                SourceArn=f"arn:aws:execute-api:{REGION}:{account}:{api_id}/*/{method}"
                          f"{path.replace('{flagKey}', '*')}")
    if not missing(gateway.get_stage, "NotFoundException", ApiId=api_id, StageName="$default"):
        gateway.create_stage(ApiId=api_id, StageName="$default", AutoDeploy=True)
    return api["ApiEndpoint"]


def signed_request(session, method, url, body=None, headers=None):
    data = json.dumps(body) if body is not None else None
    request_headers = {"content-type": "application/json", **(headers or {})}
    request = AWSRequest(method=method, url=url, data=data, headers=request_headers)
    SigV4Auth(session.get_credentials().get_frozen_credentials(), "execute-api", REGION).add_auth(request)
    return URLLib3Session(timeout=15).send(request.prepare())


def verify(session, endpoint):
    import time
    url = endpoint + "/evaluate"
    for attempt in range(6):
        result = signed_request(session, "POST", url, {"flagKey": "new_cart"})
        if result.status_code == 200:
            break
        if attempt < 5:
            time.sleep(4)
    print("POST /evaluate:", result.status_code, result.text)
    print("API request ID:", result.headers.get("x-amzn-requestid") or result.headers.get("apigw-requestid"))
    assert result.status_code == 200 and json.loads(result.text)["flagKey"] == "new_cart"
    unsigned = URLLib3Session(timeout=15).send(AWSRequest(method="POST", url=url,
        data='{"flagKey":"new_cart"}', headers={"content-type": "application/json"}).prepare())
    print("Unsigned POST /evaluate:", unsigned.status_code)
    assert unsigned.status_code in (401, 403)

    base = endpoint + "/flags"
    test_key = "codex_week2_smoke"
    body = {"flagKey": test_key, "enabled": True, "userRules": {}, "groupRules": [],
            "rolloutPercentage": None, "defaultValue": False}
    created = signed_request(session, "POST", base, body)
    print("POST /flags:", created.status_code, created.text)
    assert created.status_code in (201, 409)
    if created.status_code == 409:
        current = signed_request(session, "GET", base + "/" + test_key)
        version = json.loads(current.text)["version"]
    else:
        version = json.loads(created.text)["version"]
    fetched = signed_request(session, "GET", base + "/" + test_key)
    print("GET /flags/{flagKey}:", fetched.status_code, fetched.text)
    assert fetched.status_code == 200 and json.loads(fetched.text)["flagKey"] == test_key
    update_body = {key: value for key, value in body.items() if key != "flagKey"}
    update_body["enabled"] = False
    updated = signed_request(session, "PUT", base + "/" + test_key, update_body,
                             {"if-match": f'"{version}"'})
    print("PUT /flags/{flagKey}:", updated.status_code, updated.text)
    assert updated.status_code == 200 and json.loads(updated.text)["version"] == version + 1
    stale = signed_request(session, "PUT", base + "/" + test_key, update_body,
                           {"if-match": f'"{version}"'})
    print("Stale PUT:", stale.status_code)
    assert stale.status_code == 412
    deleted = signed_request(session, "DELETE", base + "/" + test_key,
                             headers={"if-match": f'"{version + 1}"'})
    print("DELETE /flags/{flagKey}:", deleted.status_code)
    assert deleted.status_code == 204


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--account", required=True, help="Expected Learner Lab account ID")
    args = parser.parse_args()
    session = boto3.Session(region_name=REGION)
    if session.client("sts").get_caller_identity()["Account"] != args.account:
        raise SystemExit("Account mismatch – deployment stopped before creating resources")
    verify(session, deploy(session, args.account))
