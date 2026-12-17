# Flow Lint Lite for n8n: validate AI-written n8n workflow JSON before you import it

**Free, offline linter for n8n workflow exports.** Asked Claude Code, Cursor or ChatGPT for an n8n workflow? Run this before you import or share the JSON. It finds the structural mistakes that make an import fail or a workflow break silently. One Python file, standard library only.

[![tests](https://github.com/NorthlineSystems/n8n-flow-lint-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/NorthlineSystems/n8n-flow-lint-lite/actions/workflows/tests.yml) ![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-1F5BFF.svg) ![License: Free Sampler](https://img.shields.io/badge/License-Free%20Sampler-1F5BFF.svg) ![Dependencies: none](https://img.shields.io/badge/dependencies-none-1F5BFF.svg) ![Network: none](https://img.shields.io/badge/network-none-1F5BFF.svg)

## What it checks

| ID | Level | Finds |
|---|---|---|
| N01 | FAIL | Not a valid n8n workflow export |
| N02 | FAIL | Connection to or from a node that does not exist |
| N03 | WARN | Orphan node (no input, no output) |
| N04 | WARN | No trigger node |
| N08 | FAIL | Expression references a missing node (`$('Name')` / `$node['Name']`), typical after a rename |
| N10 | FAIL | Duplicate node names |

## Short example

```text
$ python3 flow_lint_lite.py examples/broken-workflow.json
  FAIL N02  [Enrich Lead] Connection starts at a node that does not exist
        fix: Remove the stale connection or re-add the node
```

## Quick start (30 seconds)

```bash
git clone https://github.com/NorthlineSystems/n8n-flow-lint-lite.git
python3 n8n-flow-lint-lite/flow_lint_lite.py my-workflow.json
python3 n8n-flow-lint-lite/flow_lint_lite.py workflows/                 # every .json in a folder
python3 n8n-flow-lint-lite/flow_lint_lite.py my-workflow.json --fail-on WARN   # for CI
```

Exit code 0 = nothing blocking, 1 = findings at or above `--fail-on`. Tell your agent: *"After you write the workflow JSON, run flow_lint_lite.py on it and fix every FAIL before you hand it over."*

## Example output

`python3 flow_lint_lite.py examples/`

```text
== examples/broken-workflow.json
  FAIL N02  [Enrich Lead] Connection starts at a node that does not exist
        fix: Remove the stale connection or re-add the node
  FAIL N08  [Format Lead] Expression references missing node 'Get Lead'
        fix: Fix the node name in the expression
  FAIL N10  [Post to Slack] Duplicate node name
        fix: Rename one node; references by name become ambiguous
  WARN N03  [Old Filter] Orphan node: no input and no output
        fix: Connect it or delete it
  WARN N04  [-] No trigger node: the workflow can only run manually
        fix: Add a Schedule, Webhook or app trigger
== examples/good-workflow.json
  PASS  no structural problems found

Not checked by Lite (Flow Lint Pro): N05 hardcoded credentials, N06 unauthenticated webhooks, N07 HTTP timeout/retry, N09 error workflow, N11 disabled nodes, N12 pinned customer data
```

## Lite vs Pro

| | Lite (this repo, free) | Flow Lint Pro |
|---|:---:|:---:|
| Structure checks N01, N02, N03, N04, N08, N10 | ✅ | ✅ |
| N05 hardcoded credentials (OpenAI, Stripe, Slack, GitHub, AWS, Google keys, Bearer tokens, Authorization headers) | | ✅ |
| N06 webhook without authentication | | ✅ |
| N07 HTTP Request without timeout or Retry On Fail | | ✅ |
| N09 no error workflow, N11 disabled nodes left behind, N12 pinned test data (may hold customer data) | | ✅ |
| Score per workflow and JSON output | | ✅ |
| Agent skill for Claude Code / Codex with a build workflow (plan nodes, write JSON, lint, fix, hand over) and a Cursor rule | | ✅ |

Flow Lint Pro details and purchase: see the primary link at the end of this README.

## Limits

Works on exports from the n8n editor (… > Download) and on JSON written by an AI agent. It reads the file only, nothing is sent anywhere. Pattern-based checks can miss problems, so still test the workflow in n8n.

n8n is a trademark of its owner. This project is independent and not affiliated with n8n.

## Support

Questions, bug reports or a false positive? Open an issue in this repository, or email northlinesystems@proton.me with the command you ran, the output (secrets masked) and your Python version. Please do not paste private code or credentials into a public issue.

**Primary link: [Flow Lint Pro: features and purchase](https://northlinesystems.pages.dev/flow-lint-n8n?utm_source=github&utm_medium=readme&utm_campaign=n8n-flow-lint-lite)**

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

Free to use, modify and share (Northline Systems Free Sampler License v1.0, see [LICENSE](LICENSE)); not for resale. Flow Lint Pro is a separate, paid product by Northline Systems. Questions: northlinesystems@proton.me
