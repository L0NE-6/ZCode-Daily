import importlib.util
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load_script(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CN = load_script("zcode_cn_balance_test", "zcode_cn_daily.py")
INTL = load_script("zcode_intl_balance_test", "zcode_intl_daily.py")


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code
        self.content = b"{}"

    def json(self):
        return self.payload


class ZCodeBalanceTests(unittest.TestCase):
    def test_default_app_version_is_420(self):
        self.assertEqual(CN.DEFAULT_APP_VERSION, "4.2.0")
        self.assertEqual(INTL.DEFAULT_APP_VERSION, "4.2.0")

    def test_claim_sends_captcha_region_header(self):
        for module in (CN, INTL):
            with mock.patch.object(module, "request", return_value=FakeResponse({})) as req:
                module.claim("jwt", "plan-1", "device-1", "captcha-param")
            headers = req.call_args.kwargs["headers"]
            self.assertEqual(headers["X-Aliyun-Captcha-Verify-Param"], "captcha-param")
            self.assertEqual(headers["X-Aliyun-Captcha-Verify-Region"], "cn")

    def test_claim_without_captcha_omits_captcha_headers(self):
        with mock.patch.object(CN, "request", return_value=FakeResponse({})) as req:
            CN.claim("jwt", "plan-1", "device-1", "")
        headers = req.call_args.kwargs["headers"]
        self.assertNotIn("X-Aliyun-Captcha-Verify-Param", headers)
        self.assertNotIn("X-Aliyun-Captcha-Verify-Region", headers)

    def test_parse_balance_sums_active_plan_buckets(self):
        payload = {
            "code": 0,
            "data": {
                "server_time": 1000,
                "plans": [
                    {"plan_id": "p1", "user_plan_id": "u1", "name": "Start Plan", "status": "active", "ends_at": 2000},
                    {"plan_id": "p2", "user_plan_id": "u2", "name": "Expired", "status": "active", "ends_at": 900},
                    {"plan_id": "p3", "user_plan_id": "u3", "name": "Pending", "status": "active", "starts_at": 1500},
                ],
                "balances": [
                    {"plan_id": "p1", "user_plan_id": "u1", "remaining_units": 120.5},
                    {"plan_id": "p2", "user_plan_id": "u2", "remaining_units": 999},
                    {"plan_id": "p3", "user_plan_id": "u3", "remaining_units": 888},
                    {"plan_id": "p9", "user_plan_id": "u9", "remaining_units": 777},
                ],
            },
        }
        info = CN.parse_balance(payload)
        self.assertEqual(info["remaining"], 120.5)
        self.assertEqual(info["plans"], ["Start Plan"])
        self.assertEqual(info["buckets"], 1)

    def test_parse_balance_skips_expired_buckets_when_no_plans(self):
        payload = {
            "code": 0,
            "data": {
                "server_time": 1000,
                "balances": [
                    {"plan_id": "p1", "remaining_units": 10, "expires_at": 900},
                    {"plan_id": "p2", "remaining_units": 20, "expires_at": 1500},
                ],
            },
        }
        info = CN.parse_balance(payload)
        self.assertEqual(info["remaining"], 20)

    def test_parse_balance_enterprise(self):
        info = CN.parse_balance({"data": {"displayMode": "enterprise"}})
        self.assertTrue(info["enterprise"])
        self.assertEqual(CN.balance_text(info), "余额：企业版（按 token 计量）")

    def test_balance_text_formatting(self):
        self.assertEqual(
            CN.balance_text({"remaining": 120.0, "plans": ["Start Plan"]}),
            "余额：120（Start Plan）",
        )
        self.assertEqual(CN.balance_text({"remaining": 12.5, "plans": []}), "余额：12.50")
        self.assertEqual(CN.balance_text(None), "")

    def test_query_balance_handles_errors(self):
        with mock.patch.object(CN, "request", return_value=FakeResponse({}, 500)):
            self.assertIsNone(CN.query_balance("jwt", "dev"))
        with mock.patch.object(CN, "request", return_value=FakeResponse({"code": 401, "msg": "bad"})):
            self.assertIsNone(CN.query_balance("jwt", "dev"))
        with mock.patch.object(CN, "request", side_effect=RuntimeError("boom")):
            self.assertIsNone(CN.query_balance("jwt", "dev"))

    def test_query_balance_reads_upstream(self):
        payload = {
            "code": 0,
            "data": {
                "server_time": 1000,
                "plans": [{"plan_id": "p1", "user_plan_id": "u1", "name": "Start Plan", "status": "active"}],
                "balances": [{"plan_id": "p1", "user_plan_id": "u1", "remaining_units": 42}],
            },
        }
        with mock.patch.object(CN, "request", return_value=FakeResponse(payload)) as req:
            info = CN.query_balance("jwt", "dev")
        self.assertEqual(info["remaining"], 42)
        url = req.call_args.args[1]
        self.assertIn("/api/v1/zcode-plan/billing/balance", url)
        self.assertIn("app_version=" + CN.app_version(), url)
        headers = req.call_args.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer jwt")
        self.assertEqual(headers["X-Device-Mid"], "dev")


if __name__ == "__main__":
    unittest.main()
