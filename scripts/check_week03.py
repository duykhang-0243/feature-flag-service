"""Check the sample targeting rules and optionally call the deployed SDK endpoint."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def check_profiles():
    spec = importlib.util.spec_from_file_location("evaluation", ROOT / "backend/lambda/evaluation.py")
    evaluation = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(evaluation)
    flags = json.loads((ROOT / "docs/database-design/sample-feature-flags.json").read_text())
    flag = next(item for item in flags if item["flagKey"] == "new_cart")
    for subject, groups, expected in [
        ("tester01", {"control"}, (True, "USER_OVERRIDE")),
        ("blocked01", {"vip"}, (False, "USER_OVERRIDE")),
        ("guest01", {"vip"}, (True, "GROUP_MATCH")),
        ("guest02", {"vip", "control"}, (False, "GROUP_MATCH")),
    ]:
        actual = evaluation.decide(flag, subject, groups)
        print("local", subject, sorted(groups), *actual)
        if actual != expected:
            raise SystemExit("Unexpected targeting decision")


def check_aws():
    import boto3
    sys.path.insert(0, str(ROOT / "sdk/python"))
    from feature_flags import FeatureFlagClient

    session = boto3.Session(region_name="us-east-1")
    pages = session.client("apigatewayv2").get_paginator("get_apis").paginate()
    urls = [api["ApiEndpoint"] for page in pages for api in page.get("Items", [])
            if api["Name"] == "feature-flags-dev-evaluation" and api["ProtocolType"] == "HTTP"]
    if len(urls) != 1:
        raise SystemExit("Expected one project HTTP API in this Learner Lab")
    decision = FeatureFlagClient(urls[0], session=session, ttl_seconds=0).evaluate("new_cart")
    print("AWS SDK", json.dumps(decision))
    if (decision.get("flagKey") != "new_cart" or decision.get("enabled") is not True
            or decision.get("reason") != "USER_OVERRIDE"):
        raise SystemExit("Expected the seeded new_cart decision for the Lab profile")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aws", action="store_true", help="also call the existing Learner Lab API")
    args = parser.parse_args()
    check_profiles()
    if args.aws:
        check_aws()
