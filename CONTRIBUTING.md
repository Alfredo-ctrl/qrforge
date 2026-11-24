# Contributing

qrforge grows by adding encoders. An encoder is one function in `qrforge/codes.py` plus a CLI subcommand and an MCP tool.

Rules:

- One encoder does one thing. Keep it under 15 lines if you can.
- Never break the JSON contract: `qrforge describe` must keep working, and every encoder must run on any valid input.
- Add a test in `tests/test_codes.py` that makes the code and checks the file.
- Run `python -m unittest` before opening a PR.

That's it.
