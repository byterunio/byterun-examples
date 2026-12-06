# Data analyst agent (SQL + files + Python)

An OpenAI tool-calling agent that combines several data sources in one analysis, entirely inside a ByteRun project:

| Source | How |
|---|---|
| Database | `project.connections()`, `project.schema()`, `project.sql()`; results load into remote Python as `df_<name>` |
| CSV / JSON files | `--file PATH` uploads with `project.upload()` to `data/<name>` |
| Generated data | the model writes and runs Python with `project.exec()` |

Outputs: a written answer with evidence, charts and Markdown/CSV reports built remotely with pandas and matplotlib. Everything the agent saves under `reports/` is fetched with `project.download()` into `./outputs`.

## Requirements

- Python 3.10+, ByteRun SDK 0.0.7, an OpenAI API key
- A ByteRun API key with `exec` and `files` permissions, plus `sql` and a configured data connection if you want database queries. Without a connection the agent works on uploaded files only.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
byterun login                       # or: export BYTERUN_API_KEY=...
export OPENAI_API_KEY=...
```

## Run

Files only (no database needed):

```bash
python main.py --file sample_data/sales.csv "Which region dropped sharply versus its own trend, and when? Chart it."
```

Database plus an uploaded file plus a simulation, in one question:

```bash
python main.py --file sample_data/targets.csv \
  "Compare actual churn rate by region (database) with target_churn_pct in targets.csv. \
Simulate a 10% price rise adding 1.5 points of churn per region. Chart actual vs target vs simulated and write a Markdown report in reports/."
```

`sample_data/targets.csv` assumes a `customers` table with `region` and `churned` columns whose regions are `apac`, `europe` and `north-america`; adapt it to your own schema.

Options: `--model` (default `gpt-4.1`, or `OPENAI_MODEL`), `--output-dir` (default `./outputs`), `--keep-running` (the project is otherwise stopped on exit).

## How it works

1. Files from `--file` are uploaded; the agent is told their remote paths.
2. The model discovers connections and schemas, then runs targeted read-only SQL.
3. Each SQL result is loaded into the project with `byterun.load_result(result_id)`. `byterun` is injected into the project's kernel by the platform and is not importable, so do not `import byterun` there or `pip install byterun` into the project: the PyPI package shadows the injected module.
4. `run_python` joins, models and charts the data. Output is truncated to 6000 characters and tracebacks are trimmed so the model can read and fix its own errors.
5. When it finishes, files under `reports/` are downloaded.

The remote workspace persists between runs, so `reports/` may also contain files from earlier runs.

## Safety

- The SQL guard is a basic application-level check, not a SQL parser or a security boundary. Use read-only database credentials.
- A ByteRun project is not a sandbox. Model-generated Python runs with the project's privileges. Use a dedicated project and least-privilege connections, and do not expose this to untrusted users.
- Database and file contents are untrusted input. The prompt tells the model to ignore instructions in data, but that is not a security boundary.
- Models can misread joins or overstate results. The prompt asks it to check join keys and report caveats; still check the numbers against the downloaded report.

## Limits

A reference implementation: single default project, Chat Completions API, no auth, streaming, persistence or model-call retries. Uploads and downloads are one file per call.
