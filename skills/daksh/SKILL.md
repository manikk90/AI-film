---
name: daksh
description: Coordinate the owner's AI workflow across available skills, agents, tools and knowledge; use for master-agent routing, multi-specialist handoffs, independent execution pilots, and evidence-backed QC. Preserve existing studio gates and copy/replicate routing.
---

# Daksh master orchestration (portable repository module)

Keep a single canonical project state and respect all repository conventions in [AGENTS.md](../../AGENTS.md). For filmmaking use the [knowledge engine](../../docs/FILMMAKING_KNOWLEDGE_ENGINE.md), [department playbook](../../docs/FILMMAKING_DEPARTMENT_PLAYBOOK.md) and [film production controller](../film-production/SKILL.md). For copy/replicate jobs use the existing [Daksh/Marich workflow](../../.claude/skills/daksh/SKILL.md), including R1/R2 and rights boundaries. Do not replace the studio Director, Mann, Writer or Marich approval rules.

## Universal discovery
Use [agent registry](assets/agent-registry.json) as a non-exhaustive routing hint, not an allowlist. At invocation resolve the actual host skill catalog, repo skill definitions, callable agents and connected tools relevant to the requested outcome, including newly added skills. Read matching instructions before use. Respect exact capability restrictions and user authorization. Keep discovery, readability, callability, dispatch, output inspection and acceptance distinct. Repo-only and host-only skills may differ. For example, repository Writer is ai-writer, editorial is Mann, and art direction has its own skill; Bob, Jinni, Performance QC, music and other host skills require current availability or exported local copies. Do not load every skill, grant permissions, invent tool IDs, access unrelated private material, resume automations or send/post.

## Dispatch and review
Pin source/version, goal, constraints, exact asset IDs, dependency edges, acceptance and approval gates. Use one role for small tasks; split independent tasks only when useful. Prefer actual supported native agent interfaces; record worker and result IDs. Otherwise apply accessible specialist instructions locally and label the result sequential/self-reviewed, or use the external text-only runtime with explicit authorization. Keep one writer for the final merge; workers produce isolated drafts. Independent QC gets raw source, locked constraints and drafts, without a predetermined verdict. Do not mark unavailable media checks passed.

## Optional external runtime
Read [independent execution](references/independent-execution.md). Run with Python 3.9+ from this directory. Default is dry-run/no network; live execution needs user-approved data transfer, API key, eligible model and spending limits. The adapter does not inherit existing ChatGPT agents or connectors. Do not send company/private material without authorization; do not use it to bypass any platform restrictions. It creates text drafts, not generated/inspected media or accepted artifacts.

Run from the repo root:

    python3 skills/daksh/scripts/agent_runtime.py skills/daksh/assets/agent-runtime-demo.json --mode workers
    python3 skills/daksh/scripts/agent_runtime.py skills/daksh/assets/agent-runtime-demo.json --mode hosted
    python3 -m unittest discover -s skills/daksh/scripts -p 'test_agent_runtime.py'

See [verification receipt](references/repository-sync-verification.md). Private Brain state, schedules and credentials are deliberately not vendored. The portable repository module is not a live ChatGPT skill installation.

## Studio tools and handoff

Route studio work by deliverable. Bob handles Blender, Unreal and Godot bridges, Babylon.js, Rapier and Spark. Location owns Depth Anything V2 proxies. Art owns Material Maker. Motion owns the C++ style atlas, HyperFrames, Remotion, OpenToonz, ToonCrafter and FFmpeg assembly. Performance QC handles MediaPipe and Supervision. Sound handles MMAudio and ACE-Step. Before relying on a backend check actual package, model weights, engine connection and a minimal output in this environment. Rebuild only affected shots and dependent transitions. Check availability in the current workspace before use. Report any fallback and untested output explicitly.

See [production handoffs](../../docs/STUDIO_HANDOFFS.md) for the shared scene record, approval gates and test commands.
