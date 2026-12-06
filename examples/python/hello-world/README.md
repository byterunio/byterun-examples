# Hello World

The smallest ByteRun program: start a project, run Python on it, and read the result.

SDK calls shown: `ByteRun()`, `client.project()`, `project.exec()`, `project.stop()`.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
byterun login                       # or: export BYTERUN_API_KEY=...
```

The key needs the `exec` permission and project lifecycle access.

## Run

```bash
python main.py
```

Expected output (the Python version depends on your project's template):

```
Hello from ByteRun on Python 3.x.y
sum computed remotely: 10
ok: False | error: ZeroDivisionError
```

The first run starts the project, so it can take a little while. The project is stopped at the end.

## What it shows

1. `project.exec(code)` runs code remotely and returns a result with `stdout`, `stderr`, `ok` and `error`.
2. Variables persist between calls, because the code runs in the same kernel.
3. A Python exception in your code comes back as `result.error`; it is not raised locally. SDK or request problems raise `ByteRunError`.

Next: [CSV analysis](../../data-analytics/csv-analysis).
