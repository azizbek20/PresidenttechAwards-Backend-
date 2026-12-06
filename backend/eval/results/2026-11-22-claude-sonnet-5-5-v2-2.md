# Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2

Labels `labels.csv` (split `test`): 103 images, 103 Claude calls, 0 errors.

| Metric | Value | 95% CI |
|---|---|---|
| Sensitivity (referable DR, grade ≥ 2), excluding UNGRADABLE | 88.5% (54/61) | 78.2%–94.3% |
| Sensitivity, counting UNGRADABLE as a miss | 84.4% (54/64) | 73.6%–91.3% |
| Specificity, excluding UNGRADABLE | 77.8% (28/36) | 61.9%–88.3% |
| Specificity, counting UNGRADABLE as not cleared | 71.8% (28/39) | 56.2%–83.5% |
| Ungradable fundus | 5.8% (referable 4.7%, non-referable 7.7%) | |
| Non-fundus rejected | — (0/0) | |
| Latency p50 / p95 | 3654 ms / 8638 ms | |
| Cost | $2.48 total, $0.0241 per scan | |

Referable 2×2 (UNGRADABLE excluded): TP 54, FN 7, FP 8, TN 28.

## Pass bar (MIGRATION_PLAN.md §8)

Split `test`. The minimums count scored images only; the sensitivity and specificity criteria use the rows that exclude UNGRADABLE.

| Criterion | Result |
|---|---|
| referable_scored>=100 | FAIL |
| non_referable_scored>=100 | FAIL |
| sensitivity>=0.90 | FAIL |
| specificity>=0.80 | FAIL |
| non_fundus_all_ungradable | FAIL |
| no_errors | PASS |
| held_out_split | PASS |

**Overall: FAIL.** Until the pass bar is met, results are decision support only and every result is confirmed by an ophthalmologist.
