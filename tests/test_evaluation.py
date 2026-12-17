import importlib.util
from decimal import Decimal
from pathlib import Path
import unittest

MODULE_PATH = Path(__file__).resolve().parents[1] / "backend" / "lambda" / "evaluation.py"
SPEC = importlib.util.spec_from_file_location("evaluation", MODULE_PATH)
evaluation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evaluation)


class EvaluationTests(unittest.TestCase):
    def base(self):
        return {"enabled": True, "userRules": {}, "groupRules": [],
                "rolloutPercentage": None, "defaultValue": False}

    def test_global_off_has_highest_priority(self):
        flag = {**self.base(), "enabled": False, "userRules": {"tester01": True}}
        self.assertEqual(evaluation.decide(flag, "tester01", {"vip"}), (False, "GLOBAL_OFF"))

    def test_user_override_precedes_group_rule(self):
        flag = {**self.base(), "userRules": {"tester01": False},
                "groupRules": [{"group": "vip", "value": True}]}
        self.assertEqual(evaluation.decide(flag, "tester01", {"vip"}), (False, "USER_OVERRIDE"))

    def test_group_rule_and_default(self):
        flag = {**self.base(), "groupRules": [{"group": "vip", "value": True}]}
        self.assertEqual(evaluation.decide(flag, "user", {"vip"}), (True, "GROUP_MATCH"))
        self.assertEqual(evaluation.decide(flag, "user", set()), (False, "DEFAULT"))

    def test_rollout_boundaries(self):
        for percentage, expected in ((0, False), (100, True)):
            flag = {**self.base(), "rolloutPercentage": percentage}
            self.assertEqual(evaluation.decide({**flag, "flagKey": "new_cart"}, "user", set())[0], expected)

    def test_rejects_unknown_fields_and_bool_rollout(self):
        with self.assertRaises(ValueError):
            evaluation.validate_config({**self.base(), "unexpected": "value"})
        with self.assertRaises(ValueError):
            evaluation.validate_config({**self.base(), "rolloutPercentage": True})

    def test_rejects_duplicate_group_rule(self):
        with self.assertRaises(ValueError):
            evaluation.validate_config({**self.base(), "groupRules": [
                {"group": "vip", "value": True}, {"group": "vip", "value": False}]})

    def test_response_serializes_dynamodb_decimal_numbers(self):
        result = evaluation.response(200, {"version": Decimal("2"), "rollout": Decimal("12.5")})
        self.assertEqual(result["body"], '{"version": 2, "rollout": 12.5}')


if __name__ == "__main__":
    unittest.main()
