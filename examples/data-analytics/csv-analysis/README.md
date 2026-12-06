# CSV analysis agent

An OpenAI model plans and writes pandas code; ByteRun runs it. One tool (`run_python`, backed by `project.exec`) in a persistent kernel, so the agent loads the data once and keeps working on it. Charts it saves under `out/` are downloaded when it finishes.

SDK calls shown: `project.upload`, `project.exec`, `project.download`, `project.stop`.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
byterun login                       # or: export BYTERUN_API_KEY=...
export OPENAI_API_KEY=...
```

The key needs the `exec` and `files` permissions.

## Run

```bash
python data_analyst_agent.py data/sales.csv "Is there any month where a region's revenue dropped sharply versus its own trend?"
```

`data/sales.csv` is synthetic: 12 months x 4 regions x 3 products, with the South region's sales dropping in June and July.

By default the project is stopped afterwards; pass `--keep-running` to leave it running.

## Notes

- The agent's code runs in your ByteRun project, not on your machine. A project is not a sandbox for untrusted code: only use data and prompts you trust.
- Python errors go back to the model as tool results, so it can read the traceback and fix its own code.
- For database and multi-source analysis see [`../data-analyst-agent`](../data-analyst-agent).
