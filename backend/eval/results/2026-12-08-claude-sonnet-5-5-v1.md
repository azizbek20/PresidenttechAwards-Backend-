# Claude DR eval — 2026-12-08, claude-sonnet-5-5, prompt v1

Labels `labels.csv` (split `test`): 103 images, 103 Claude calls, 0 errors.

| Metric | Value | 95% CI |
|---|---|---|
| Sensitivity (referable DR, grade ≥ 2), excluding UNGRADABLE | 91.1% (51/56) | 80.7%–96.1% |
| Sensitivity, counting UNGRADABLE as a miss | 79.7% (51/64) | 68.3%–87.7% |
| Specificity, excluding UNGRADABLE | 78.1% (25/32) | 61.2%–89.0% |
| Specificity, counting UNGRADABLE as not cleared | 64.1% (25/39) | 48.4%–77.3% |
| Ungradable fundus | 14.6% (referable 12.5%, non-referable 17.9%) | |
| Non-fundus rejected | — (0/0) | |
| Latency p50 / p95 | 3973 ms / 9353 ms | |
| Cost | $1.64 total, $0.0159 per scan | |

Referable 2×2 (UNGRADABLE excluded): TP 51, FN 5, FP 7, TN 25.

## Pass bar (MIGRATION_PLAN.md §8)

Split `test`. The minimums count scored images only; the sensitivity and specificity criteria use the rows that exclude UNGRADABLE.

| Criterion | Result |
|---|---|
| referable_scored>=100 | FAIL |
| non_referable_scored>=100 | FAIL |
| sensitivity>=0.90 | PASS |
| specificity>=0.80 | FAIL |
| non_fundus_all_ungradable | FAIL |
| no_errors | PASS |
| held_out_split | PASS |

**Overall: FAIL.** Until the pass bar is met, results are decision support only and every result is confirmed by an ophthalmologist.
