import tempfile
import unittest
from pathlib import Path

import app


class FakeAgent:
    def __init__(self, session_dir: str):
        self.session_dir = session_dir
        self.run_calls = []
        self.reset_called = False

    def run(self, message, success_criteria, dataset_filename, history):
        self.run_calls.append((message, success_criteria, dataset_filename, history))
        chart_path = Path(self.session_dir) / "chart_summary.png"
        chart_path.write_text("fake image bytes", encoding="utf-8")
        updated_history = history + [{"role": "assistant", "content": "analysis complete"}]
        return updated_history, {"messages": []}

    def reset(self):
        self.reset_called = True
        replacement_dir = Path(self.session_dir).parent / "replacement-session"
        replacement_dir.mkdir(parents=True, exist_ok=True)
        return FakeAgent(str(replacement_dir))


class AppTests(unittest.TestCase):
    def test_process_message_copies_dataset_and_returns_chart_gallery_update(self):
        with tempfile.TemporaryDirectory() as session_dir, tempfile.TemporaryDirectory() as upload_dir:
            dataset_path = Path(upload_dir) / "sales.csv"
            dataset_path.write_text("amount\n10\n20\n", encoding="utf-8")
            agent = FakeAgent(session_dir)

            history, returned_agent, message_update, chart_update = app.process_message(
                agent,
                "Analyze this file",
                "Include a chart",
                str(dataset_path),
                [],
            )

            copied_dataset = Path(session_dir) / "sales.csv"
            self.assertTrue(copied_dataset.exists())
            self.assertEqual(agent.run_calls[0][2], "sales.csv")
            self.assertIs(returned_agent, agent)
            self.assertEqual(history[-1]["content"], "analysis complete")
            self.assertEqual(message_update["value"], "")
            self.assertTrue(chart_update["visible"])
            self.assertIn("chart_summary.png", chart_update["value"][0])

    def test_reset_agent_cleans_session_directory(self):
        with tempfile.TemporaryDirectory() as root_dir:
            session_dir = Path(root_dir) / "active-session"
            session_dir.mkdir()
            (session_dir / "dataset.csv").write_text("a\n1\n", encoding="utf-8")
            agent = FakeAgent(str(session_dir))

            history, new_agent, *_ = app.reset_agent(agent)

            self.assertEqual(history, [])
            self.assertTrue(agent.reset_called)
            self.assertFalse(session_dir.exists())
            self.assertIsInstance(new_agent, FakeAgent)


if __name__ == "__main__":
    unittest.main()
