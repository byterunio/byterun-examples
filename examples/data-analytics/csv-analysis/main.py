# Copyright 2026 ByteRun.io
# Licensed under the Apache License, Version 2.0; see the LICENSE file in the repository root.

"""A small data analyst agent: an OpenAI model plans and writes the code, ByteRun runs it.

    export BYTERUN_API_KEY=...        # or run `byterun login`
    export OPENAI_API_KEY=...
    pip install -r requirements.txt
    python main.py data/sales.csv "Which region is underperforming, and when did it start?"

How it works
  1. The CSV is uploaded to your ByteRun project's workspace.
  2. The model gets one tool, `run_python`, backed by `project.exec`. The kernel keeps state between calls, so the
     agent can load the data once and keep working on the same DataFrame.
  3. Python errors come back as tool results, so the agent can read the traceback and fix its own code.
  4. Anything the agent saves under `out/` (charts, cleaned CSVs) is downloaded to ./out when it finishes.

The agent's code runs in your ByteRun project, not on your machine. ByteRun is not a sandbox for untrusted code,
so only point this at data and prompts you trust.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from openai import OpenAI
from byterun import ByteRun, ByteRunError, Project

MODEL = "gpt-4.1"      # override with --model
MAX_TURNS = 15          # tool-use rounds before giving up
MAX_TOOL_CHARS = 6000   # cap what we feed back to the model per call
ANSI = re.compile(r"\x1b\[[0-9;]*m")  # tracebacks arrive colour-coded

SYSTEM = """You are a careful data analyst. You have a persistent Python kernel (pandas, numpy and matplotlib are
available) through the run_python tool. The user's file is in the kernel's working directory.

Work like this:
- Start by looking at the data: shape, dtypes, head, nulls. Never assume column meanings.
- Do the computation in code and quote real numbers from the output. Do not estimate from memory.
- Only print() output comes back: the value of a bare last expression is NOT shown, so always print(...) what you
  want to see.
- Print compact output (aggregates, head()), never whole tables. Long output is truncated.
- Variables persist between calls, so load the data once.
- Save any chart as a PNG in out/ (create the folder) and never call plt.show().
- If code fails, read the traceback and fix it.

Finish with a short answer: the finding first, then the 2-4 numbers that support it, then any caveat
(data quality, small samples, assumptions). Mention the files you saved in out/."""

TOOLS = [{
    "type": "function",
    "function": {
        "name": "run_python",
        "description": "Run Python in a persistent kernel. Variables and imports are kept between calls. "
                       "Only print() output is returned, not the value of the last expression. Also returns stderr and any traceback.",
        "parameters": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "Python source to execute."}},
            "required": ["code"],
        },
    },
}]


def run_python(project: Project, code: str) -> tuple[str, bool]:
    """Run code in the project and format the result for the model. Returns (text, is_error)."""
    try:
        result = project.exec(code, timeout=120)
    except ByteRunError as error:  # a problem with the request itself, not with the agent's code
        return f"ByteRun error: {error}", True
    parts = []
    if result.stdout:
        parts.append(result.stdout)
    if result.stderr:
        parts.append(f"[stderr]\n{result.stderr}")
    if result.error:
        parts.append(f"[{result.error.name}: {result.error.message}]\n" + ANSI.sub("", "\n".join(result.error.traceback[-6:])))
    elif result.status != "COMPLETED":
        parts.append(f"[run ended with status {result.status}]")
    text = "\n".join(parts) or "(no output)"
    if len(text) > MAX_TOOL_CHARS:
        text = text[:MAX_TOOL_CHARS] + f"\n... [truncated, {len(text) - MAX_TOOL_CHARS} more characters]"
    return text, not result.ok


def analyse(project: Project, remote_file: str, question: str, model: str) -> str:
    llm = OpenAI()
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"The data file is `{remote_file}`.\n\nQuestion: {question}"}]
    for _ in range(MAX_TURNS):
        message = llm.chat.completions.create(model=model, tools=TOOLS, messages=messages).choices[0].message
        messages.append(message)
        if not message.tool_calls:
            return message.content or ""
        for call in message.tool_calls:
            code = json.loads(call.function.arguments).get("code", "")
            print(f"\n--- run_python ---\n{code}", file=sys.stderr)
            output, _ = run_python(project, code)
            print(f"--- output ---\n{output}", file=sys.stderr)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": output})
    return f"Stopped after {MAX_TURNS} tool rounds without a final answer."


def fetch_outputs(project: Project, local_dir: Path) -> list[Path]:
    """Download whatever the agent saved under out/ in the project."""
    listing = project.exec("import os, json; print(json.dumps(sorted(f for f in os.listdir('out')"
                           " if os.path.isfile(os.path.join('out', f))) if os.path.isdir('out') else []))")
    names = json.loads(listing.stdout.strip() or "[]")
    local_dir.mkdir(exist_ok=True)
    return [project.download(f"out/{name}", local_dir / name, overwrite=True) for name in names]


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask a question about a CSV; an agent analyses it on ByteRun.")
    parser.add_argument("csv", type=Path)
    parser.add_argument("question")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--project", help="project name (default: the key's default project)")
    parser.add_argument("--keep-running", action="store_true", help="do not stop the project afterwards")
    args = parser.parse_args()

    with ByteRun() as client:
        project = client.project(args.project) if args.project else client.project()
        try:
            remote = args.csv.name
            project.upload(remote, args.csv, overwrite=True)
            answer = analyse(project, remote, args.question, args.model)
            print("\n" + answer)
            for path in fetch_outputs(project, Path("out")):
                print(f"saved {path}")
        finally:
            if not args.keep_running:
                project.stop()  # a running project uses your plan's compute hours


if __name__ == "__main__":
    main()
