# Copyright 2026 ByteRun.io
# Licensed under the Apache License, Version 2.0; see the LICENSE file in the repository root.

"""Hello, ByteRun: run your first Python on a remote project.

    byterun login                  # or: export BYTERUN_API_KEY=...
    pip install -r requirements.txt
    python main.py
"""

from byterun import ByteRun

with ByteRun() as client:
    project = client.project()  # the API key's default project; it is started on the first exec
    try:
        # 1. Run code remotely and read what it printed.
        result = project.exec("import platform\nprint('Hello from ByteRun on Python', platform.python_version())")
        print(result.stdout, end="")

        # 2. The kernel keeps state between calls.
        project.exec("numbers = [1, 2, 3, 4]")
        result = project.exec("print(sum(numbers))")
        print("sum computed remotely:", result.stdout.strip())

        # 3. A Python error does not raise here: it comes back on the result.
        result = project.exec("1 / 0")
        print("ok:", result.ok, "| error:", result.error.name if result.error else None)
    finally:
        project.stop()  # a running project uses your plan's compute hours
