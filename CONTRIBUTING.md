# Contributing

qrforge grows by adding code kinds. One kind is one function in `qrforge/codes.py` plus one CLI subcommand.

Rules:

- One function does one thing. Never print secrets: no password, no full Wi-Fi string in the output.
- Never break the JSON contract: every command prints JSON, errors go to stderr as `{"error": ...}`.
- A new feature touches code, test, README, MCP description and example in the same commit.
- Add a test in `tests/test_codes.py` for anything new.
- Run `python -m unittest discover -s tests` before opening a PR.
- One commit per change, with a message that says why, not just what.
