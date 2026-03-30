# 📊 Data Analyst Agent

An autonomous data analyst built on the Sidekick architecture (LangGraph + OpenAI).
Upload a CSV, ask a question, and watch the agent write Python, run it, and return
non-trivial insights — including charts, anomaly detection, and recommendations.

## Architecture

```
User prompt + CSV
      │
      ▼
┌─────────────┐   tool_calls   ┌──────────────────┐
│   Worker    │ ──────────────▶│  ToolNode         │
│  (gpt-4o-   │ ◀──────────── │  PythonREPL       │
│   mini)     │                │  FileManagement   │
└──────┬──────┘                │  WebSearch        │
       │ text reply            │  Wikipedia        │
       ▼                       └──────────────────┘
┌─────────────┐
│  Evaluator  │ ── criteria_met=True ──▶ END
│  (gpt-4o-   │
│   mini)     │ ── criteria_met=False ─▶ Worker (retry)
└─────────────┘
```

### Key design decisions

| Sidekick (original) | Data Analyst Agent |
|---|---|
| General-purpose worker | Forced Python-first worker |
| Generic evaluator | Evaluator checks `insights_are_non_trivial` |
| No file upload | Gradio `gr.File` → copied to `sandbox/` |
| No chart display | `gr.Gallery` shows saved `.png` files |
| Playwright browser tools | Removed (not needed for data tasks) |

## Setup

```bash
# 1. Install deps
pip install -r requirements.txt

# 2. Create .env
cp .env.example .env
# Fill in OPENAI_API_KEY (and optionally SERPER_API_KEY)

# 3. Run
python app.py
```

## .env keys

```
OPENAI_API_KEY=sk-...
SERPER_API_KEY=...        # optional, enables web search
OPENROUTER_API_KEY=...    # optional, switches the app to OpenRouter
OPENROUTER_MODEL=anthropic/claude-3.7-sonnet
OPENROUTER_REASONING_MAX_TOKENS=2048
```

## What the agent does with your CSV

1. **Inspection** — shape, dtypes, `.describe()`
2. **Correlation analysis** — top correlated pairs
3. **Anomaly detection** — IQR or z-score outliers
4. **Trend analysis** — time-series or category trends
5. **Chart generation** — saved to `sandbox/chart_*.png`, displayed in UI
6. **Recommendations** — concrete next steps

## Project structure

```
data_analyst_agent/
├── app.py              # Gradio UI
├── analyst.py          # DataAnalystAgent (LangGraph graph)
├── analyst_tools.py    # Tool definitions
├── requirements.txt
├── .env.example
└── sandbox/            # Agent writes files here
```
