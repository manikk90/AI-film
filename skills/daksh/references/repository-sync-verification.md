# Repository sync verification | 2026-12-08

Source: owner-authorized Daksh independent runtime skill package, generated in the current conversation.

- Re-ran the full local Daksh package suite: 86 tests, all passed (71 existing package regressions + 15 runtime tests). Elapsed 12.346 seconds. This is local software evidence, not GitHub CI.
- Both hosted and workers dry-run preflights succeeded without requests. No API key, eligible model, real API request, live worker, paid generation, cinematic media or independent reviewer execution was observed.
- The following files were read back from the repository branch and matched original Git blob hashes byte for byte:

| File relative to skills/daksh | Original Git blob |
|---|---|
| scripts/agent_runtime.py | 34b2cee674065f5ee1156d7f376226c710712008 |
| scripts/test_agent_runtime.py | 923d2fdb883a95c1f6bc0cd499cab2e5c6dc4961 |
| assets/agent-runtime-demo.json | 2a50f360b516c8432850eadc3cb38ead3395bbd0 |
| assets/agent-registry.json | 5554411429ff36d48f19091851c377b62165da9f |
| references/independent-execution.md | be811403096b266b26e93d9669e59b12d2538b33 |

The repository vendors the 15 adapter test cases, not the private Daksh brain, automation state, or the remaining 71 package-level regression cases. Those 71 belong to the original full package; do not claim the repository alone runs all 86.

Local rerun result:

    .BLOCKED: Refusing to overwrite existing receipt
    ......BLOCKED: Live mode requires --model, an environment API key, and a new --output receipt
    ...............................................................................
    ----------------------------------------------------------------------
    Ran 86 tests in 12.346s

    OK

The BLOCKED lines are expected negative tests. Repository-specific skill routing was added separately to preserve existing Marich/copy gates and direct the general orchestration workflow. A registry entry is not an installation or execution receipt.
