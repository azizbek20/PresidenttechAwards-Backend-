# Claude external-eye eval — 2026-12-08, claude-sonnet-5-5, external-eye-prompt-v1

Labels `labels.csv` | analyzer `claude-sonnet-5-5/external-eye-prompt-v1`: 298 images (298 in-catalogue, 0 `out_of_catalogue`), 298 Claude calls (267 answered), 0 stopped by quality gate, 3 model `UNGRADABLE`, 31 errors.

## Strict per-class metrics (in-catalogue only)

Strict counting: a true-X image is correct only if prediction == X; `GATE`, `UNGRADABLE`, and `ERROR` all count as failures. `out_of_catalogue` (Uveitis) is excluded from catalogue recall and precision.

| Class | Count (n) | Correct (TP) | Strict recall | Wilson 95% CI | Precision | Predicted | GATE | UNGRADABLE | ERROR |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| normal | 98 | 85 | 86.7% | 78.6%–92.1% | 85.9% | 99 | 0 | 3 | 9 |
| cataract | 100 | 83 | 83.0% | 74.5%–89.1% | 98.8% | 84 | 0 | 0 | 3 |
| conjunctivitis | 100 | 49 | 49.0% | 39.4%–58.7% | 98.0% | 50 | 0 | 0 | 19 |
| ptosis (proxy) | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |

## Abnormal vs normal (in-catalogue only)

Any gradable prediction other than `normal` (and not `UNGRADABLE`) counts as abnormal.

| Metric | Value | Wilson 95% CI |
|---|---|---|
| Strict abnormal sensitivity (`GATE`/`UNGRADABLE`/`ERROR` = miss) | 82.0% (164/200) | 76.1%–86.7% |
| Strict normal specificity (`GATE`/`UNGRADABLE`/`ERROR` = not cleared) | 86.7% (85/98) | 78.6%–92.1% |
| Scored-only abnormal sensitivity (excluding `GATE`/`UNGRADABLE`/`ERROR`) | 92.1% (164/178) | |
| Scored-only normal specificity (excluding `GATE`/`UNGRADABLE`/`ERROR`) | 98.8% (85/86) | |

## Ungradable rate, latency, tokens, and cost

| Metric | Value |
|---|---|
| Total `UNGRADABLE` rate (`GATE` + model `UNGRADABLE`) | 1.0% (3/298) |
| Quality gate stopped (`GATE`) | 0.0% (0/298) |
| Model `UNGRADABLE` (`gradable=false` or `image_type=other`) | 1.0% (3/298) |
| Mean input / output tokens per answered call | 2285.8 / 1375.7 |
| Latency mean / p50 / p95 | 9702 ms / 10561 ms / 13567 ms |
| Cost total / mean per answered call | $4.8936 / $0.0183 |

## Confusion matrix (rows = true code, columns = outcome)

| True \\ Outcome | normal | cataract | conjunctivitis | ptosis (proxy) | blepharitis | scleral_icterus | eyelid_disorder | hordeolum | entropion | ectropion | pterygium | pinguecula | subconjunctival_hemorrhage | corneal_opacity | UNGRADABLE | ERROR | GATE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 85 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 3 | 9 | 0 |
| cataract | 9 | 83 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 0 |
| conjunctivitis | 5 | 1 | 49 | 0 | 2 | 2 | 2 | 1 | 1 | 11 | 1 | 0 | 4 | 2 | 0 | 19 | 0 |
| ptosis (proxy) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| out_of_catalogue | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Out-of-catalogue predictions (`Uveitis` -> `out_of_catalogue`)

Reported separately; never counted as a miss. Total images: 0.

_No out-of-catalogue images in this run._

## Limitations

- **Web-search images, not phone captures:** the public datasets used so far (Mendeley `n9zp473wfw`, Kaggle cataract and conjunctivitis sets) are web search images, not photos taken with the app's phone camera.
- **No per-image expert grades:** the Mendeley labels were checked by one professor; the Kaggle sets state no reviewer at all. Some labels are visibly wrong.
- **Proxy label:** `ptosis (proxy)` maps from the Mendeley `Eyelid` ("eyelid drooping") folder, whose dataset description also includes swelling, irritation, and lumps.
- **No patient IDs:** these datasets have no `patient_id`, so no patient-level split is possible.
- **Single run, no repeat:** this is one run without repeated evaluation.
- **Smoke test only:** this is a smoke test, not evidence of clinical accuracy.
