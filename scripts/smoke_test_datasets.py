from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "datasets"
OUTPUT_PATH = ROOT / "smoke_test_results.json"
sys.path.insert(0, str(ROOT))

from app import _collect_charts, process_message
from analyst import DataAnalystAgent


def run_case(dataset_path: Path) -> dict:
    agent = DataAnalystAgent(max_iterations=3, max_worker_turns=16)
    agent.setup()

    prompt = (
        "Analyze this dataset. Use Python, identify important trends, call out anomalies or "
        "outliers where relevant, mention meaningful correlations if present, and finish with "
        "actionable recommendations. Save a chart if the data benefits from one."
    )
    success_criteria = (
        "Use Python and provide non-trivial insights grounded in the uploaded dataset. "
        "Include trends, anomalies when relevant, and recommendations."
    )

    history, _, _, chart_update, evaluator_update = process_message(
        agent,
        prompt,
        success_criteria,
        str(dataset_path),
        [],
    )

    charts = _collect_charts(agent.session_dir)
    assistant_messages = [msg["content"] for msg in history if msg["role"] == "assistant"]
    final_reply = assistant_messages[-2] if len(assistant_messages) >= 2 else ""
    evaluator_reply = evaluator_update.get("value", "")

    return {
        "dataset": dataset_path.name,
        "history_length": len(history),
        "charts_visible": bool(chart_update.get("visible")),
        "chart_count": len(charts),
        "final_reply_excerpt": final_reply[:500],
        "evaluator_excerpt": evaluator_reply[:500],
    }


def main() -> None:
    results = []
    for dataset in sorted(DATASET_DIR.glob("*.csv")):
        try:
            results.append(run_case(dataset))
        except Exception as exc:  # pragma: no cover - smoke-test reporting path
            results.append(
                {
                    "dataset": dataset.name,
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    OUTPUT_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
