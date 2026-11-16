"""Offline checks: real SQLite and Streamlit UI, with model calls stubbed in tests only."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from t2s.db import execute
from t2s.methods import METHODS
from t2s.methods.common import MethodResult

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("retail_builder", ROOT / "demo/build_retail_db.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = builder.build(Path(cls.tmp.name) / "retail # test.sqlite")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_all_reference_queries(self):
        questions = [json.loads(s) for s in (ROOT / "demo/questions_vi.jsonl").read_text(encoding="utf-8").splitlines() if s]
        self.assertEqual(len(questions), 15)
        for q in questions:
            if q["SQL"]:
                with self.subTest(question=q["question_id"]):
                    self.assertTrue(execute(self.path, q["SQL"], 30).ok)

    def test_write_and_multi_statement_blocked(self):
        before = execute(self.path, "SELECT COUNT(*) FROM orders", 5).rows
        for sql in ["DELETE FROM orders", "DROP TABLE orders", "SELECT 1; DELETE FROM orders", "WITH x AS (SELECT 1) DELETE FROM orders"]:
            with self.subTest(sql=sql):
                self.assertFalse(execute(self.path, sql, 5).ok)
        self.assertEqual(execute(self.path, "SELECT COUNT(*) FROM orders", 5).rows, before)

    def test_bad_database_returns_error(self):
        result = execute(self.path.parent / "missing.sqlite", "SELECT 1", 5)
        self.assertFalse(result.ok)
        self.assertEqual(result.error_type, "error")

    def test_timeout(self):
        query = "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM n) SELECT sum(x) FROM n"
        self.assertEqual(execute(self.path, query, 0.01).error_type, "timeout")


class AppTests(unittest.TestCase):
    def app(self):
        app = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=30).run()
        self.assertFalse(app.exception)
        return app

    def test_reference_mode_and_edited_evidence(self):
        app = self.app()
        self.assertTrue(app.get("html"))
        app.text_input[0].set_value("Changed business definition").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.get("html"))

    def test_safety_preview(self):
        app = self.app()
        questions = next(box for box in app.selectbox if len(box.options) == 16)
        questions.select(questions.options[14]).run()
        self.assertFalse(app.exception)
        self.assertTrue(app.warning)

    def test_missing_key_is_inline_error(self):
        app = self.app()
        with patch("t2s.config.api_settings", side_effect=RuntimeError("Missing test API key")):
            app.radio[0].set_value(app.radio[0].options[1]).run()
            app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.error), 3)

    def test_replay_mode_without_api(self):
        app = self.app()
        questions = next(box for box in app.selectbox if len(box.options) == 16)
        questions.select(next(o for o in questions.options if o.startswith("11."))).run()
        with patch("t2s.config.api_settings", side_effect=AssertionError("replay must not call the API")):
            app.radio[0].set_value(app.radio[0].options[2]).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.success), 3)
        self.assertTrue(app.get("html"))

    def test_clarification_adds_the_choice_to_the_note(self):
        from t2s.clarify import Clarification
        app = self.app()
        seen = []
        def answer(example, llm, cfg):
            seen.append(example.evidence)
            return MethodResult(sql="SELECT 1")
        fake = Clarification(True, "Doanh thu gộp hay thuần?", ["Doanh thu gộp", "Doanh thu thuần sau đổi trả"])
        with patch.dict(METHODS, {k: answer for k in ("fixed", "refine", "agent")}), \
                patch("t2s.config.api_settings", return_value=("test", "http://unused")), \
                patch("t2s.llm.LLM", return_value=None), patch("t2s.clarify.clarify", return_value=fake):
            app.radio[0].set_value(app.radio[0].options[1]).run()
            next(c for c in app.checkbox if c.label.startswith("Cho model hỏi lại")).check().run()
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertFalse(seen)  # nothing runs before the user answers
            self.assertTrue(any("hỏi lại" in w.value for w in app.warning))
            choice = app.radio[1]
            choice.set_value("Doanh thu thuần sau đổi trả").run()
            next(b for b in app.button if b.label.startswith("Tiếp tục")).click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(seen), 3)
        self.assertTrue(all("Người dùng làm rõ: Doanh thu thuần sau đổi trả" in e for e in seen))
        self.assertFalse(app.success)  # the reference answer no longer applies after clarification

    def test_clarify_parser(self):
        from t2s.clarify import parse
        self.assertEqual(parse('{"ambiguous": false}'), (False, "", []))
        self.assertEqual(parse('x {"ambiguous": true, "question": "Q?", "options": ["a", "b"]} y'), (True, "Q?", ["a", "b"]))
        self.assertEqual(parse('{"ambiguous": true, "question": "Q?", "options": ["only one"]}'), (False, "", []))
        self.assertEqual(parse("not json"), (False, "", []))

    def test_live_ui_and_stale_results(self):
        app = self.app()
        def answer(example, llm, cfg):
            return MethodResult(sql=example.gold_sql)
        with patch.dict(METHODS, {k: answer for k in ("fixed", "refine", "agent")}), patch("t2s.config.api_settings", return_value=("test", "http://unused")), patch("t2s.llm.LLM", return_value=None):
            app.radio[0].set_value(app.radio[0].options[1]).run()
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.success), 3)
            app.text_area[0].set_value("Different question").run()
            self.assertFalse(app.exception)
            self.assertFalse(app.success)
            self.assertFalse("outcomes" in app.session_state)


if __name__ == "__main__":
    unittest.main()
