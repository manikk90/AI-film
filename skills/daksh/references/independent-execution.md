# Independent execution adapter (8 December 2026)

Use native collaboration tools in the current host when actually advertised and permitted. Otherwise use the optional external `scripts/agent_runtime.py` only when the user has authorized API use, data transfer and cost. It is a text-only execution adapter, not a permission elevation, installed-agent launcher, automatic sync, or media generation system. The existing orchestrator ledger remains the project authority; import actual receipts as evidence only after inspecting outputs.

## Run a safe local pilot

From the extracted Daksh skill folder:

```bash
python3 scripts/agent_runtime.py assets/agent-runtime-demo.json --mode workers
python3 scripts/agent_runtime.py assets/agent-runtime-demo.json --mode hosted
```

Both commands are dry runs: no API calls. For live execution the owner must configure `OPENAI_API_KEY` securely in their local environment, confirm an eligible model in their own API account, review the exact manifest and selected files, set an API project budget/limits, and run explicitly:

```bash
python3 scripts/agent_runtime.py assets/agent-runtime-demo.json --mode workers --model YOUR_ENABLED_MODEL --live --output run-workers.json
```

For provider-hosted subagent spawning use `--mode hosted` with a beta-eligible model, e.g. the model documented by the current provider guide if the account permits it. Do not automatically retry or switch modes after a failed live request. `--parallel` defaults to 3; `--max-output-tokens` defaults to 2500 per HTTP request. Neither is a monetary spending guarantee. Hosted mode uses one client request but can execute multiple hosted turns, whose token usage may be higher.

## Select actual specialist skills

Pass a local directory containing named skill folders via `--skills-root /path/to/skills` (repeat for other explicitly authorized roots). Manifest worker example: `{"id":"writer","goal":"Develop a beat sheet, preserving the locked source","skill":"ai-writer","resources":["references/selected.md"]}`. Omit resources unless needed; use existing relative paths only. Missing or duplicate local copies block execution. The script reads only explicitly named SKILL.md and text resources; it does not read ChatGPT's installed skills or connector credentials automatically. Export/maintain the relevant current versions yourself. Text files are fingerprinted. Source and selected instructions are sent to the API in live mode; do not include secrets or unauthorized employer material. `store:false` requests no response storage via the API, not a guarantee about all provider retention.

## Two real execution modes, once authorized

- **workers**: separate parallel Responses API requests, one per selected role, no shared conversation history. Then a distinct fresh review request with raw source/drafts, followed by a distinct Daksh synthesis request. This enforces a bounded call count (workers + 2); failures prevent synthesis, and completed partial results remain available. Individual worker requests use the same model by default. The reviewer checks text only, not media or human approval.
- **hosted**: the OpenAI Responses multi-agent beta receives a root task and selected specialist context. It can spawn/message/wait for subagents within the request. Inspect provider-attributed final worker messages and spawn receipts; a root answer alone is insufficient. The adapter records observed names/counts and does not claim each planned role completed from a count alone. Hosted agents share configured tools; this adapter exposes no external tools. Use workers mode for more predictable per-role dispatch.

Neither mode invokes existing ChatGPT named agents as separate saved configurations. It instantiates task-specific workers using supplied skill instructions. Neither grants arbitrary external tools. Add integrations only through explicit, scoped permissions and tested adapters. Keep project mutations and human approvals outside worker calls; the controller owns merge. No network request or payment was executed during adapter validation.

Official references: [Responses multi-agent beta](https://developers.openai.com/api/docs/guides/responses-multi-agent), [Responses create API](https://developers.openai.com/api/reference/resources/responses/methods/create), [Agents SDK orchestration](https://developers.openai.com/api/docs/guides/agents/orchestration).

## Verification receipt

2026-12-08: 86 software tests passed (71 existing Daksh tests and 15 new adapter tests). Tested manifest validation, local skill selection and path boundaries, dry-run/no-key gates, hosted payload and trace parsing, parallel mock dispatch, fresh review and root synthesis, duplicate receipt detection and partial failure. Both modes completed their dry-run preflight. No API key was configured in the task environment; no real model worker, billing, account eligibility or creative quality test was observed. A successful mock is not live execution. Live acceptance: a user-authorized synthetic pilot returns provider IDs for the distinct worker, review and root requests, or provider-attributed hosted subagent evidence; inspect the result and actual usage before declaring that path live.
