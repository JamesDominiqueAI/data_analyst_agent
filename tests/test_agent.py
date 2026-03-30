import unittest

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from analyst import DataAnalystAgent, EvaluatorOutput


class FakeStructuredLLM:
    def __init__(self, result):
        self.result = result
        self.last_messages = None

    def invoke(self, messages):
        self.last_messages = messages
        return self.result


class AgentTests(unittest.TestCase):
    def test_worker_router_routes_to_tools_when_tool_calls_exist(self):
        agent = DataAnalystAgent()
        state = {
            "messages": [AIMessage(content="", tool_calls=[{"name": "python_repl", "args": {}, "id": "1"}])],
        }
        self.assertEqual(agent.worker_router(state), "tools")

    def test_worker_router_routes_to_evaluator_without_tool_calls(self):
        agent = DataAnalystAgent()
        state = {"messages": [AIMessage(content="final answer")]}
        self.assertEqual(agent.worker_router(state), "evaluator")

    def test_evaluator_includes_tool_evidence_and_enforces_iteration_limit(self):
        agent = DataAnalystAgent(max_iterations=2)
        fake_llm = FakeStructuredLLM(
            EvaluatorOutput(
                feedback="Needs deeper analysis",
                success_criteria_met=False,
                user_input_needed=False,
                insights_are_non_trivial=False,
            )
        )
        agent.evaluator_llm_with_output = fake_llm

        state = {
            "messages": [
                HumanMessage(content="Analyze the dataset"),
                ToolMessage(content="(10, 4)", name="python_repl", tool_call_id="tool-1"),
                AIMessage(content="Here is a descriptive summary."),
            ],
            "success_criteria": "Use Python and provide non-trivial insights.",
            "dataset_filename": "sales.csv",
            "session_dir": "sandbox/test-session",
            "feedback_on_work": None,
            "success_criteria_met": False,
            "user_input_needed": False,
            "max_iterations": 2,
            "iteration_count": 1,
            "tool_calls_made": ["python_repl"],
            "tool_outputs_observed": ["python_repl"],
        }

        result = agent.evaluator(state)

        self.assertTrue(result["user_input_needed"])
        self.assertEqual(result["iteration_count"], 2)
        self.assertIn("Maximum retry limit reached", result["feedback_on_work"])
        prompt = fake_llm.last_messages[1].content
        self.assertIn("Tool calls made: ['python_repl']", prompt)
        self.assertIn("Python output observed: True", prompt)

    def test_extract_tool_outputs_returns_tool_names(self):
        agent = DataAnalystAgent()
        outputs = agent._extract_tool_outputs(
            [
                AIMessage(content="thinking"),
                ToolMessage(content="ok", name="python_repl", tool_call_id="tool-1"),
                ToolMessage(content="saved", name="write_file", tool_call_id="tool-2"),
            ]
        )
        self.assertEqual(outputs, ["python_repl", "write_file"])


if __name__ == "__main__":
    unittest.main()
