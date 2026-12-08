# External-eye evaluation

How well does `POST /api/v1/analyze` with `analysis_type=external_eye` (Claude vision, prompt `external-eye-prompt-v1`) name what is in an eye photo? This page holds the tools, the data, the first measured result and what it does and does not prove.

**Short answer:** on 298 web photos, Claude named cataract right 83% of the time, conjunctivitis 49% and a normal eye 87%, and one request in ten failed on a too-strict server check (fixed on 2026-12-09; the 31 photos that failed now all pass). It is a smoke test on web photos, not clinical evidence.

## Results (2026-12-08)

`claude-sonnet-5-5`, prompt `external-eye-prompt-v1`, production gate settings, 298 photos, one run. Cost $4.89 ($0.018 per photo); latency 9.7 s mean, 13.6 s p95. Full report: `eval/results/2026-12-08-claude-sonnet-5-5-external-eye.md` (and `.json`, one row per photo).

| Class | Correct, all photos (strict) | Correct, photos Claude answered | When Claude names it, right |
|---|---|---|---|
| normal | 86.7% (85/98), CI 78.6–92.1 | 98.8% (85/86) | 85.9% |
| cataract | 83.0% (83/100), CI 74.5–89.1 | 85.6% (83/97) | 98.8% |
| conjunctivitis | 49.0% (49/100), CI 39.4–58.7 | 60.5% (49/81) | 98.0% |

Sick vs healthy (any finding other than `normal` counts as sick): strict sensitivity 82.0% (164/200, CI 76.1–86.7) and specificity 86.7% (85/98, CI 78.6–92.1). On answered photos only: 92.1% (164/178) and 98.8% (85/86). The retina pass bar (strict sensitivity ≥ 90%, specificity ≥ 80%) is not met, because errors count as misses.

What the numbers say:

1. **One request in ten fails (31/298, 10.4%, CI 7.4–14.4).** Claude answers, but the backend rejects the answer when its 21 probabilities do not add up to 1.0 within ±0.01 (`app/analysis/claude_analyzer.py`: "finding probabilities do not sum to 1.0"). Claude's sums drift between about 0.98 and 1.02. Re-sending the 31 photos once: 27 passed, 4 failed the same check (sums 0.984–1.014). In the app this is `500 inference_error`, and a retry usually works. Fixed on 2026-12-09 (PR #44): a sum within ±0.05 of 1.0 is now renormalised to 1.0. Re-sending the same 31 photos through the fixed code (2026-12-09): all 31 passed (Claude's raw sums 0.986–1.029, rescaled to 1.0), 29 of 31 were named correctly, none ungradable, $0.44. Counting those answers with the first run gives cataract 85/100, conjunctivitis 67/100 and normal 94/98: two runs combined, not a fresh measurement.
2. **When Claude answers, a healthy eye is almost never called sick** (1 of 86, as `pinguecula`), and a named cataract or conjunctivitis is almost always right (98–99%).
3. **Conjunctivitis is the weak class, partly because of its labels.** Of the 81 answered conjunctivitis photos, 11 came back as `ectropion`. Looking at those 11, most show a sagging, turned-out lower lid in an older person, which is what ectropion looks like: the dataset filed them under conjunctivitis, and Claude may well be right. Others: 5 `normal`, 4 `subconjunctival_hemorrhage`, 2 each `blepharitis`, `scleral_icterus`, `eyelid_disorder`, `corneal_opacity`, 1 each `cataract`, `hordeolum`, `entropion`, `pterygium`. Treat 49% as a floor, not the true rate.
4. **Cataract misses** are mostly `normal` (9) and `corneal_opacity` (4, plausible for dense white lenses).
5. **Ungradable is rare:** 3 of 298, all on normal photos. No photo was stopped by the quality gate.

Not measured: ptosis and the other 17 catalogue findings, real photos from the app's camera, children, and dim light. Precision depends on how common each finding is; with three classes in equal parts it is higher than it would be in a clinic.

Next steps, in order:

1. Re-run the whole harness (about $5) for fresh totals in one run; so far only the 31 photos that failed were re-sent.
2. Collect about 100 real photos taken with the app, labelled by an eye doctor. It is the only way to learn real-world accuracy.
3. Have an eye doctor relabel the 32 conjunctivitis photos that Claude answered with another finding, then recount. Change the prompt only if the doctor agrees with the dataset, and measure any prompt change with this harness before shipping.

## What runs

| Step | File | Notes |
|---|---|---|
| Prepare data | `eval/prepare_external_eye_kaggle.py` | Two Kaggle zips into `labels.csv`. Used for the result below. |
| Prepare data (not usable) | `eval/prepare_external_eye_mendeley.py` | Mendeley DOI `10.17632/n9zp473wfw.2`. 96% of its sample is under the 300 px production minimum, so almost nothing reaches Claude. Kept for the record. |
| Measure | `eval/run_external_eye_eval.py` | Same steps as production before Claude (size cap, format check, decode, quality gate), then `ClaudeExternalEyeAnalyzer` unchanged. Only the image goes to Claude. |

Fixed rules, set before any run:

- **Prediction.** `UNGRADABLE` if the gate stops the photo, or Claude says `gradable=false` or `image_type="other"`. Otherwise Claude's `top_finding`.
- **Strict counting.** A photo labelled X counts as correct only if the prediction is X. `UNGRADABLE`, gate stops and errors are failures, never `normal`.
- **Intervals.** Wilson 95% for every rate.

## Data

Both sets are web images with no patient IDs and no per-image expert grading. Use them for internal measurement only: no training, no redistribution.

| Kaggle set | Folders → code | Kaggle licence field | Zip SHA-256 (first 16) |
|---|---|---|---|
| `nandanp6/cataract-image-dataset` (scraped from Bing) | `cataract` → `cataract`, `normal` → `normal` | copyright-authors | `f6cba1cdd9d8da0f` |
| `revengerdna/conjunctivitis-dataset` (origin not stated) | `Effected` → `conjunctivitis`, `Normal` → `normal` | MIT | `d7dd09e54f0b3b02` |

Cleaning (`prepare_external_eye_kaggle.py`, seed `20261208`):

| Step | Photos |
|---|---:|
| Labelled photos in both zips | 1,969 |
| Exact copies removed (same bytes, same label) | 772 |
| Same bytes under two labels | 0 |
| Near-copies removed (8x8 average hash, distance ≤ 4, same label) | 147 |
| Near-copies under two labels (all copies removed) | 9 |
| Below 300 px on the short side | 615 |
| Usable | cataract 104, conjunctivitis 224, normal 98 |
| **Sample** | **cataract 100, conjunctivitis 100, normal 98** |

A look at 20 random photos per class found 2 to 3 per class whose label looked wrong or doubtful (for example a "cataract" photo with a clear pupil, a "conjunctivitis" photo without redness). Most "normal" photos are stock or beauty shots. Neither set has ptosis or any of the other 17 catalogue findings.

## How to run

From `backend/` with the dev venv. The Anthropic key comes from `backend/.env` or the shell; set `EYE_ENV_FILE` to read another `.env` file without the key passing through the shell.

```bash
kaggle datasets download -d nandanp6/cataract-image-dataset -p eval/data/kaggle_cataract
kaggle datasets download -d revengerdna/conjunctivitis-dataset -p eval/data/kaggle_conjunctivitis
python eval/prepare_external_eye_kaggle.py \
  --cataract-zip eval/data/kaggle_cataract/cataract-image-dataset.zip \
  --conjunctivitis-zip eval/data/kaggle_conjunctivitis/conjunctivitis-dataset.zip \
  --out-dir eval/data/external_eye_kaggle
# free: prints settings and the upper-bound cost, sends nothing
QUALITY_BLUR_MIN_VAR=8 MAX_UPLOAD_MB=30 python eval/run_external_eye_eval.py \
  --labels eval/data/external_eye_kaggle/labels.csv --max-cost 0
# billed
QUALITY_BLUR_MIN_VAR=8 MAX_UPLOAD_MB=30 python eval/run_external_eye_eval.py \
  --labels eval/data/external_eye_kaggle/labels.csv --concurrency 3 --max-cost 15 --yes
```

`QUALITY_BLUR_MIN_VAR=8` is production's value. `MAX_UPLOAD_MB=30` differs from production (4): 13 stock photos are larger than 4 MB, and the backend shrinks every photo to 1568 px before Claude anyway (`prepare_jpeg`), so the limit changes nothing Claude sees. With 4 MB those 13 would count as errors.

Everything under `eval/data/` is git-ignored. Reports go to `eval/results/<date>-<model>-external-eye.{json,md}`.
