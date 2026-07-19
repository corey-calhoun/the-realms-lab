# Contributing

1. Discuss large topology/security changes in an issue.
2. Branch from `develop`; never commit directly to `main`.
3. Create a virtual environment and install `.[dev]`.
4. Write a failing test before Python behavior, then implement the smallest passing change.
5. Run `pytest -q`, `ruff check .`, `yamllint .`, and available Vagrant/Ansible syntax checks.
6. Update learner-facing documentation and `CHANGELOG.md`.
7. Use focused commits. Never commit `.local`, `.build`, `.state`, `.logs`, `.vagrant`, boxes, keys, tokens, or credentials.

Infrastructure contributions must remain isolated by default, reject bridged/public networking, avoid shell interpolation, check external command return codes, redact secrets, and require confirmation for destructive actions. PRs must state hardware testing actually performed; static review is not a VM deployment test.
