# Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2

Labels `labels.csv` (split `test`): 5 images, 5 Claude calls, 0 errors.

| Metric | Value | 95% CI |
|---|---|---|
| Sensitivity (referable DR, grade ≥ 2), excluding UNGRADABLE | — (0/0) | — |
| Sensitivity, counting UNGRADABLE as a miss | — (0/0) | — |
| Specificity, excluding UNGRADABLE | 100.0% (5/5) | 56.6%–100.0% |
| Specificity, counting UNGRADABLE as not cleared | 100.0% (5/5) | 56.6%–100.0% |
| Ungradable fundus | 0.0% (referable —, non-referable 0.0%) | |
| Non-fundus rejected | — (0/0) | |
| Latency p50 / p95 | 4244 ms / 5563 ms | |
| Cost | $0.11 total, $0.0227 per scan | |

Referable 2×2 (UNGRADABLE excluded): TP 0, FN 0, FP 0, TN 5.

## Pass bar (MIGRATION_PLAN.md §8)

Split `test`, pilot limited to 5 per folder. The minimums count scored images only; the sensitivity and specificity criteria use the rows that exclude UNGRADABLE.

| Criterion | Result |
|---|---|
| referable_scored>=100 | FAIL |
| non_referable_scored>=100 | FAIL |
| sensitivity>=0.90 | FAIL |
| specificity>=0.80 | PASS |
| non_fundus_all_ungradable | FAIL |
| no_errors | PASS |
| held_out_split | PASS |

**Overall: FAIL.** Until the pass bar is met, results are decision support only and every result is confirmed by an ophthalmologist.
