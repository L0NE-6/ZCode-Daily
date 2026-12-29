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


CN = load_script("zcode_cn_incentive_test", "zcode_cn_daily.py")
INTL = load_script("zcode_intl_incentive_test", "zcode_intl_daily.py")


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code
        self.content = b"{}"

    def json(self):
        return self.payload


def summary_payload():
    return {
        "code": 0,
        "data": {
            "server_time": 1797563426,
            "gameplay": {"status": "online", "ends_at": 1797600000},
            "invitee": {
                "visible": True,
                "tasks": [
                    {"key": "referral_bind_code", "completed": False},
                    {"key": "newcomer_first_run", "completed": True},
                ],
                "rewards": [
                    {
                        "title": "新用户见面礼",
                        "reward_type": "newcomer",
                        "rule": "newcomer",
                        "state": "in_progress",
                        "progress": {"current": 1, "target": 2},
                        "issued": 0,
                    }
                ],
            },
            "inviter": {
                "visible": True,
                "tasks": [{"key": "invite_two", "completed": False}],
                "rewards": [
                    {
                        "title": "每周邀请奖励",
                        "reward_type": "weekend_card",
                        "rule": "weekly_two",
                        "state": "in_progress",
                        "progress": {"current": 0, "target": 2},
                        "issued": 0,
                    }
                ],
            },
        },
    }


def account():
    return {
        "note": "test",
        "jwt": "secret-jwt-value",
        "device_mid": "device-test",
        "captcha": "",
        "user_id": "user-1",
    }


class IncentiveParseTests(unittest.TestCase):
    def test_parse_summary_tasks_rewards_and_bound(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION):
                parsed = module.parse_incentive_summary(summary_payload())
                self.assertTrue(parsed["active"])
                self.assertEqual(len(parsed["tasks"]), 3)
                self.assertEqual(parsed["tasks"][0]["key"], "referral_bind_code")
                self.assertFalse(parsed["bound"])
                self.assertEqual(len(parsed["rewards"]), 2)
                self.assertEqual(parsed["rewards"][0]["title"], "新用户见面礼")
                self.assertEqual(parsed["rewards"][0]["current"], 1)
                self.assertEqual(parsed["rewards"][0]["target"], 2)
                self.assertEqual(parsed["rewards"][1]["rule"], "weekly_two")

    def test_parse_bound_when_bind_code_completed_or_inviter_present(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION):
                payload = summary_payload()
                payload["data"]["invitee"]["tasks"][0]["completed"] = True
                self.assertTrue(module.parse_incentive_summary(payload)["bound"])
                payload = summary_payload()
                payload["data"]["invitee"]["inviter"] = {"nickname": "alice"}
                self.assertTrue(module.parse_incentive_summary(payload)["bound"])

    def test_parse_summary_text(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION):
                summary = module.parse_incentive_summary(summary_payload())
                summary["ok"] = True
                text = module.incentive_summary_text(summary)
                self.assertIn("奖励任务进行中", text)
                self.assertIn("任务 1/3 完成", text)
                self.assertIn("奖励 0/2 已发放", text)
                self.assertIn("进行中", text)
                self.assertEqual(module.incentive_summary_text({"ok": False}), "")


class IncentiveRequestTests(unittest.TestCase):
    def test_query_summary_success_and_headers(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION), \
                    mock.patch.object(module, "request", return_value=FakeResponse(summary_payload())) as req:
                result = module.query_incentive_summary("jwt", "mid")
                self.assertTrue(result["ok"])
                self.assertEqual(len(result["tasks"]), 3)
                args, kwargs = req.call_args
                self.assertEqual(args[0], "GET")
                self.assertTrue(args[1].endswith("/api/v1/incentive/referral/summary"))
                headers = kwargs["headers"]
                self.assertEqual(headers["Authorization"], "Bearer jwt")
                self.assertEqual(headers["X-Device-Mid"], "mid")
                self.assertEqual(headers["X-Client-Language"], module.INCENTIVE_LANGUAGE)

    def test_query_summary_failures_are_non_fatal(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION), \
                    mock.patch.object(module, "request", side_effect=RuntimeError("boom")):
                result = module.query_incentive_summary("jwt", "mid")
                self.assertFalse(result["ok"])
                self.assertIn("奖励任务查询失败", result["error"])
            with mock.patch.object(module, "request", return_value=FakeResponse({"code": 401, "msg": "unauthorized"}, 401)):
                result = module.query_incentive_summary("jwt", "mid")
                self.assertFalse(result["ok"])
                self.assertIn("unauthorized", result["error"])
            with mock.patch.object(module, "request", return_value=FakeResponse({"code": 0, "data": {}})):
                result = module.query_incentive_summary("jwt", "mid")
                self.assertTrue(result["ok"])
                self.assertEqual(result["tasks"], [])

    def test_bind_invite_code_success_and_error(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION), \
                    mock.patch.object(
                        module, "request", return_value=FakeResponse({"code": 0, "data": {"bound": True}})
                    ) as req:
                ok, note = module.bind_invite_code("jwt", "mid", "ABCD2345", "cap-1")
                self.assertTrue(ok)
                self.assertIn("已绑定邀请码", note)
                args, kwargs = req.call_args
                self.assertEqual(args[0], "POST")
                self.assertTrue(args[1].endswith("/api/v1/incentive/referral/bind-code"))
                self.assertEqual(kwargs["body"], {"invite_code": "ABCD2345"})
                headers = kwargs["headers"]
                self.assertEqual(headers["Authorization"], "Bearer jwt")
                self.assertEqual(headers["X-Device-Mid"], "mid")
                self.assertEqual(headers["X-Aliyun-Captcha-Verify-Param"], "cap-1")
                self.assertEqual(headers["X-Aliyun-Captcha-Verify-Region"], "cn")
            with mock.patch.object(
                module, "request", return_value=FakeResponse({"code": 3505, "msg": "已绑定过邀请"}, 200)
            ):
                ok, note = module.bind_invite_code("jwt", "mid", "ABCD2345")
                self.assertFalse(ok)
                self.assertIn("已绑定过邀请", note)
            self.assertEqual(module.bind_invite_code("jwt", "mid", "bad code")[0], False)


class ClaimWrapperTests(unittest.TestCase):
    def test_do_claim_appends_incentive_summary_and_binds_code(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION), \
                    mock.patch.object(module, "_do_claim", return_value=(True, "领取成功: Daily")), \
                    mock.patch.object(
                        module,
                        "query_incentive_summary",
                        return_value={
                            "ok": True,
                            "active": True,
                            "bound": False,
                            "tasks": [{"role": "invitee", "key": "referral_bind_code", "completed": False}],
                            "rewards": [],
                        },
                    ) as summary_mock, \
                    mock.patch.object(module, "bind_invite_code", return_value=(True, "已绑定邀请码")) as bind_mock, \
                    mock.patch.object(module, "query_balance", return_value=None), \
                    mock.patch.dict(module.os.environ, {"ZCODE_INVITE_CODE": "ABCD2345"}, clear=False), \
                    mock.patch.object(module, "PREVIEW_ONLY", False):
                ok, message = module.do_claim(account())
                self.assertTrue(ok)
                self.assertIn("领取成功: Daily", message)
                self.assertIn("奖励任务进行中", message)
                self.assertIn("已绑定邀请码", message)
                summary_mock.assert_called_once()
                bind_mock.assert_called_once()

    def test_do_claim_does_not_fail_when_summary_query_fails(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION), \
                    mock.patch.object(module, "_do_claim", return_value=(False, "当前无新套餐")), \
                    mock.patch.object(module, "query_incentive_summary", return_value={"ok": False, "error": "boom"}), \
                    mock.patch.object(module, "query_balance", return_value=None), \
                    mock.patch.dict(module.os.environ, {"ZCODE_INVITE_CODE": ""}, clear=False), \
                    mock.patch.object(module, "PREVIEW_ONLY", False):
                ok, message = module.do_claim(account())
                self.assertFalse(ok)
                self.assertEqual(message, "当前无新套餐")

    def test_preview_skips_incentive_queries(self):
        for module in (CN, INTL):
            with self.subTest(region=module.REGION), \
                    mock.patch.object(module, "_do_claim", return_value=(False, "仅预览")), \
                    mock.patch.object(module, "query_incentive_summary") as summary_mock, \
                    mock.patch.object(module, "PREVIEW_ONLY", True):
                ok, message = module.do_claim(account())
                self.assertFalse(ok)
                self.assertEqual(message, "仅预览")
                summary_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
