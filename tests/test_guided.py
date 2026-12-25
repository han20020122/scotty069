import json
import unittest

from guided import GuideManager, GUIDES, LIVE_BUDGET, ANSWER_LIMIT
from harness import MODES, DeepSeek, ProviderError


def mock_response(feedback="先核对你自己的要求，再补充一个具体细节。"):
    return {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"feedback": feedback})}}],
            "usage": {"prompt_tokens": 23, "completion_tokens": 9}}


class GuideTests(unittest.TestCase):
    def start(self, manager, mode="rubric", engine="demo", material="虚拟任务：分析学习动机，2000 words。"):
        return manager.handle({"action": "start", "mode": mode, "text": material, "engine": engine})

    def action(self, manager, view, action, **kwargs):
        return manager.handle({"action": action, "guide_id": view["guide_id"], **kwargs})

    def test_all_workflows_progress_confirm_and_review(self):
        manager = GuideManager()
        self.assertEqual(set(GUIDES), set(MODES))
        for mode in MODES:
            with self.subTest(mode=mode):
                r = self.start(manager, mode)
                self.assertEqual(r["index"], 1)
                self.assertEqual(r["total"], 4)
                self.assertFalse(r["can_next"])
                for step in range(1, r["total"]+1):
                    self.assertEqual(r["index"], step)
                    self.assertEqual(set(r["step"]), {"title", "instruction", "example", "prompt"})
                    self.assertTrue(all(isinstance(x, str) and x for x in r["step"].values()))
                    with self.assertRaises(ValueError):
                        self.action(manager, r, "next")
                    r = self.action(manager, r, "answer", answer="我的初步想法是先确认这个任务的具体要求")
                    self.assertTrue(r["can_next"])
                    self.assertEqual(r["feedback_source"], "local")
                    self.assertEqual(r["index"], step, "answer must not automatically advance")
                    r = self.action(manager, r, "next")
                self.assertTrue(r["completed"])
                self.assertIsNone(r["step"])
                self.assertFalse(r["can_next"])
                self.assertEqual(len(r["history"]), r["total"])
                self.assertTrue(all(x["confirmed"] for x in r["history"]))
                self.assertEqual(r["usage"]["requests"], 0)

    def test_layered_hints_do_not_advance(self):
        manager = GuideManager()
        r = self.start(manager)
        a = self.action(manager, r, "hint")
        self.assertEqual(a["hint_level"], 1)
        self.assertTrue(a["hint"])
        b = self.action(manager, a, "hint")
        self.assertEqual(b["hint_level"], 2)
        self.assertNotEqual(b["hint"], a["hint"])
        c = self.action(manager, b, "hint")
        self.assertEqual(c["hint"], b["hint"])
        self.assertEqual(c["index"], 1)
        self.assertFalse(c["can_next"])

    def test_uncertainty_invites_hint_not_advancement(self):
        for text in ("不知道", "我还是不懂", "我不太懂", "idk", "请给我提示"):
            with self.subTest(answer=text):
                manager = GuideManager()
                r = self.start(manager)
                r = self.action(manager, r, "answer", answer=text)
                self.assertFalse(r["can_next"])
                self.assertTrue(r["hint"])
                self.assertEqual(r["hint_level"], 1)
                self.assertEqual(r["index"], 1)

    def test_feedback_responsive_to_local_cues(self):
        manager = GuideManager()
        r = self.start(manager)
        a = self.action(manager, r, "answer", answer="我要交 2000 字报告，周五截止。")
        b = self.action(manager, a, "answer", answer="我觉得应该认真处理一下")
        self.assertNotEqual(a["feedback"], b["feedback"])
        self.assertIn("交付物或限制线索", a["feedback"])
        self.assertIn("不代表内容正确", a["feedback"])
        self.assertIn("暂未识别", b["feedback"])
        self.assertEqual(b["answer"], "我觉得应该认真处理一下")
        self.assertEqual(len(b["history"]), 1)

    def test_return_and_revise_invalidates_later_confirmations(self):
        manager = GuideManager()
        r = self.start(manager)
        r = self.action(manager, r, "answer", answer="我要交报告，2000 字")
        r = self.action(manager, r, "next")
        self.assertEqual(r["index"], 2)
        self.assertFalse(r["can_next"])
        r = self.action(manager, r, "answer", answer="我要比较不同观点并给出理由")
        r = self.action(manager, r, "next")
        self.assertEqual(r["index"], 3)
        r = self.action(manager, r, "back")
        self.assertEqual(r["index"], 2)
        self.assertEqual(r["answer"], "我要比较不同观点并给出理由")
        r = self.action(manager, r, "answer", answer="我需要分析各部分之间的联系")
        self.assertFalse(r["history"][-1]["confirmed"])
        self.assertEqual(r["history"][-1]["answer"], "我需要分析各部分之间的联系")

    def test_guardrails_before_creating_session_or_live_call(self):
        calls = []
        provider = DeepSeek(key="synthetic-fake-key", transport=lambda p: calls.append(p))
        manager = GuideManager(provider=provider)
        r = self.start(manager, engine="deepseek", material="帮我代写完整论文")
        self.assertTrue(r["guarded"])
        self.assertIsNone(r["guide_id"])
        self.assertEqual(len(manager.sessions), 0)
        self.assertEqual(calls, [])
        self.assertNotIn("帮我代写完整论文", json.dumps(r, ensure_ascii=False))
        r = self.start(manager, engine="deepseek")
        result = self.action(manager, r, "answer", answer="帮我伪造研究数据")
        self.assertTrue(result["guarded"])
        self.assertFalse(result["can_next"])
        self.assertEqual(result["history"], [])
        self.assertEqual(calls, [])
        self.assertNotIn("帮我伪造研究数据", json.dumps(result, ensure_ascii=False))
        with self.assertRaises(ValueError):
            self.action(manager, result, "next")

    def test_legitimate_discussion_not_blocked(self):
        manager = GuideManager()
        r = self.start(manager, material="什么是学术代写？课程要求讨论学术诚信。")
        self.assertFalse(r["guarded"])
        self.assertIsNotNone(r["guide_id"])

    def test_session_eviction_and_reset(self):
        manager = GuideManager(max_sessions=2)
        first = self.start(manager)
        second = self.start(manager)
        third = self.start(manager)
        self.assertEqual(len(manager.sessions), 2)
        with self.assertRaises(ValueError):
            self.action(manager, first, "hint")
        self.assertEqual(self.action(manager, second, "hint")["hint_level"], 1)
        self.assertEqual(self.action(manager, third, "reset"), {"ok": True, "guide_id": None})
        with self.assertRaises(ValueError):
            self.action(manager, third, "hint")

    def test_bad_request_and_answer_bounds(self):
        manager = GuideManager()
        for bad in (None, {}, {"action": []}, {"action": "start", "mode": "bad"},
                    {"action": "start", "mode": "topic", "text": "x"*6001},
                    {"action": "answer", "guide_id": "../path", "answer": "x"}):
            with self.subTest(request=bad):
                with self.assertRaises(ValueError):
                    manager.handle(bad)
        r = self.start(manager)
        for bad in ("", "  ", ["a"], "x" * (ANSWER_LIMIT+1)):
            with self.subTest(answer=bad):
                with self.assertRaises(ValueError):
                    self.action(manager, r, "answer", answer=bad)

    def test_live_feedback_one_attempt_no_start_hint_next_call(self):
        calls = []
        def transport(payload):
            calls.append(payload)
            return mock_response()
        manager = GuideManager(DeepSeek(key="synthetic-fake-key", transport=transport))
        r = self.start(manager, engine="deepseek")
        r = self.action(manager, r, "hint")
        self.assertEqual(calls, [])
        r = self.action(manager, r, "answer", answer="我要交2000字论文")
        self.assertEqual(len(calls), 1)
        self.assertEqual(r["usage"], {"requests": 1, "prompt_tokens": 23, "completion_tokens": 9})
        self.assertEqual(r["feedback_source"], "deepseek")
        self.assertIn("核对", r["feedback"])
        self.assertEqual(calls[0]["response_format"], {"type": "json_object"})
        self.assertNotIn("tools", calls[0])
        self.assertFalse(r["feedback_warning"])
        r = self.action(manager, r, "next")
        self.assertEqual(len(calls), 1)
        self.assertEqual(r["usage"]["requests"], 1)

    def test_live_budget_and_labeled_local_fallback(self):
        calls = []
        def transport(payload):
            calls.append(payload)
            return mock_response()
        manager = GuideManager(DeepSeek(key="synthetic-fake-key", transport=transport))
        r = self.start(manager, engine="deepseek")
        for i in range(LIVE_BUDGET+1):
            r = self.action(manager, r, "answer", answer=f"我要交报告，修订版本 {i}")
        self.assertEqual(len(calls), LIVE_BUDGET)
        self.assertEqual(r["usage"]["requests"], LIVE_BUDGET)
        self.assertEqual(r["feedback_source"], "local")
        self.assertIn("上限", r["feedback_warning"])
        self.assertEqual(r["index"], 1)
        self.assertTrue(r["can_next"])

    def test_live_failure_redacted_attempt_count(self):
        def transport(payload):
            raise ProviderError("very private synthetic error", provider_usage={"prompt_tokens": 3, "completion_tokens": True})
        manager = GuideManager(DeepSeek(key="synthetic-key", transport=transport))
        r = self.start(manager, engine="deepseek")
        r = self.action(manager, r, "answer", answer="我的私人学习材料 2000 字报告")
        self.assertEqual(r["feedback_source"], "local")
        self.assertIn("非模型反馈", r["feedback_warning"])
        self.assertEqual(r["usage"], {"requests": 1, "prompt_tokens": 3, "completion_tokens": 0})
        self.assertNotIn("very private synthetic error", json.dumps(r))
        self.assertNotIn("我的私人学习材料", json.dumps(r["trace"], ensure_ascii=False))

    def test_live_invalid_schema_rejected(self):
        def transport(payload):
            return mock_response("x" * 321)
        manager = GuideManager(DeepSeek(key="synthetic-fake-key", transport=transport))
        r = self.start(manager, engine="deepseek")
        r = self.action(manager, r, "answer", answer="我要确认 2000 字报告")
        self.assertEqual(r["usage"]["requests"], 1)
        self.assertEqual(r["feedback_source"], "local")
        self.assertIn("未通过格式校验", r["feedback_warning"])
        self.assertNotIn("x"*321, json.dumps(r))

    def test_local_only_without_configured_key_labeled(self):
        manager = GuideManager()
        r = self.start(manager, engine="deepseek")
        r = self.action(manager, r, "answer", answer="我要确认 2000 字报告")
        self.assertEqual(r["usage"]["requests"], 0)
        self.assertEqual(r["feedback_source"], "local")
        self.assertIn("未配置", r["feedback_warning"])

    def test_demo_ignores_provider_even_if_configured(self):
        calls = []
        manager = GuideManager(DeepSeek(key="synthetic-fake-key", transport=lambda p: calls.append(p)))
        r = self.start(manager)
        r = self.action(manager, r, "answer", answer="我要确认 2000 字报告")
        self.assertEqual(calls, [])
        self.assertEqual(r["feedback_source"], "local")
        self.assertEqual(r["usage"]["requests"], 0)


if __name__ == "__main__":
    unittest.main()
