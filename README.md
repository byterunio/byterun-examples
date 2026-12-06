# ByteRun Examples

Official examples for building Python applications and AI agents with [ByteRun](https://byterun.io/).

This repository will contain runnable examples showing how to build Python applications, data workflows, and AI agents on ByteRun.

> **Status:** early. Three examples are published; the rest of the roadmap is planned.

## What is ByteRun?

ByteRun provides execution infrastructure for Python workloads and AI agents. You bring your own Python code, agents, models, and workflows, and ByteRun provides the environment they run in.

It supports remote Python execution, file-based workflows, and database and SQL workflows. Which of these a given SDK version exposes may vary, so check the [Python SDK](https://github.com/byterunio/byterun-python) for what your installed version supports.

## What will you find here?

These are planned categories. Examples will be added progressively.

| Category | Description |
|---|---|
| Python Execution | Remote Python workloads, scripts, and file processing |
| Data Analytics | SQL analysis, CSV processing, and data analyst workflows |
| AI Agents | Agent workflows that use ByteRun for execution |
| Integrations | Examples using agent frameworks and external tools |

## Getting started

Start with a published example below, or see the SDK:

| Example | What it shows |
|---|---|
| [Hello World](examples/python/hello-world) | Start a project, run Python remotely, keep state between calls, read errors. |
| [CSV analysis agent](examples/data-analytics/csv-analysis) | An OpenAI agent analyses a CSV by writing pandas code that runs on ByteRun, and downloads its charts. |
| [Data analyst agent](examples/data-analytics/data-analyst-agent) | Combines SQL, uploaded files and generated data in one analysis, with charts and reports. |


- [Python SDK](https://github.com/byterunio/byterun-python): installation instructions and API usage
- [`byterun` on PyPI](https://pypi.org/project/byterun/): the published package
- [byterun.io](https://byterun.io/): create an account and learn more

## Example roadmap

Items marked done are published; the rest are **planned**, not yet implemented. They are intentions, not commitments.

- **Hello World** (done): first remote Python execution.
- **Remote Python**: execute Python workloads remotely.
- **File Processing**: upload, process, and download files.
- **CSV Analysis** (done): analyze datasets using remote Python.
- **SQL Analyst**: discover database schemas and execute SQL.
- **Data Analyst Agent** (done): answer natural-language questions about data using an AI agent.
- **OpenAI Agents Integration**: use ByteRun as the execution layer for an agent.
- **LangGraph Integration**: integrate ByteRun into a graph-based agent workflow.

As examples land, each entry will become a row in a catalogue with its name, a short description, and a link to its own README.

## Contributing

Contributions will be welcome once the first examples are in place. We expect to accept:

- Practical Python examples
- Data engineering and analytics workflows
- AI agent use cases
- Framework integrations

Contribution guidelines will be added to this repository. Until then, feel free to open an issue with an idea.

## Useful links

- [ByteRun](https://byterun.io/)
- [Python SDK](https://github.com/byterunio/byterun-python)
- [PyPI](https://pypi.org/project/byterun/)

## License

Copyright 2026 ByteRun.io. Licensed under the [Apache License 2.0](LICENSE), the same license as the [Python SDK](https://github.com/byterunio/byterun-python).
