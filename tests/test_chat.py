"""Exercise the real Flask routes with a simulated model and temporary SQLite."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from app.components import history


class ChatTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        database = patch.object(history, "DB", str(Path(temp.name) / "chat.db"))
        database.start()
        self.addCleanup(database.stop)
        from app import application

        history.create_table()
        application.app.config.update(TESTING=True)
        self.client = application.app.test_client()
        self.other = application.app.test_client()
        self.chain = Mock()
        self.chain.invoke.return_value = {"result": "The library is on the second floor."}
        model = patch.object(application, "get_qa_chain", return_value=self.chain)
        model.start()
        self.addCleanup(model.stop)

    def ask(self, prompt):
        return self.client.post("/", data={"prompt": prompt}, follow_redirects=True).data

    def test_history_is_scoped_to_one_session(self):
        self.assertIn(b"second floor", self.ask("Where is the library?"))
        self.assertNotIn(b"second floor", self.other.get("/").data)
        self.other.get("/clear")
        self.assertIn(b"second floor", self.client.get("/").data)
        self.client.get("/clear")
        self.assertNotIn(b"second floor", self.client.get("/").data)

    def test_error_preserves_draft_and_history(self):
        self.ask("Library?")
        self.chain.invoke.side_effect = RuntimeError("private details")
        page = self.ask("What time does it open?")
        self.assertIn(b"second floor", page)
        self.assertIn(b"What time does it open?", page)
        self.assertNotIn(b"private details", page)

    def test_input_and_model_output_are_escaped(self):
        self.chain.invoke.return_value = {"result": "<script>test()</script>"}
        page = self.ask("<b>hello</b>")
        self.assertIn(b"&lt;b&gt;hello", page)
        self.assertIn(b"&lt;script&gt;test()", page)

    def test_empty_question_skips_inference(self):
        self.ask("   ")
        self.chain.invoke.assert_not_called()
