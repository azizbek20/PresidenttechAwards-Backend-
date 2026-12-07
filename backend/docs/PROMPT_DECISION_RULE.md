# Prompt v1 vs v2: decision rule

**Approved by the owner on 2026-12-07, before any v1 eval result existed.** The rule is fixed: once v1's numbers are known, it doesn't change. A later rule needs a new file with a new date, and it applies only to runs made after that date.

## Why a rule first
- Production runs **v1** (zero-shot, never evaluated). **v2** (few-shot) was evaluated once, in `eval/results/2026-11-22-claude-sonnet-5-5-v2-2.md`, and failed the pass bar:
  - strict sensitivity 54/64 = **84.4%**;
  - strict specificity 28/39 = **71.8%**.
- Choosing after seeing both sets of numbers invites picking whichever metric looks best. Writing the rule first prevents that.
- Neither prompt is clinically validated, whatever this comparison shows. Both stay decision support, with ophthalmologist confirmation (`UNCERTAIN_REFERS=true`).

## The run
- **Images.** The same 103 IDRiD test images as the v2 run (64 referable, 39 non-referable), plus the same non-fundus controls.
- **Settings.** The same script (`eval/run_claude_eval.py`) and model (`claude-sonnet-5-5`), and `QUALITY_BLUR_MIN_VAR=8` (production's value). Only `PROMPT_VERSION` changes.
- **Cost.** It's billed. The owner approves it first, after reading the script's printed upper-bound estimate. The script stops above $10.
- **Errors.** An API error or timeout is rerun **once**. If it fails again, it counts as a failure (strict).

## Counting (strict)
- **Referable image:** correct only if the result is REFER. UNGRADABLE, NO_REFER or an error count as a miss.
- **Non-referable image:** correct only if the result is NO_REFER. UNGRADABLE, REFER or an error count as not cleared.
- **Non-fundus control:** correct only if the result is UNGRADABLE.

## Decision, in order
1. **Safety gate.** A prompt that calls any non-fundus control REFER or NO_REFER is out.
2. **Sensitivity first.** The prompt with the higher strict sensitivity wins…
3. **…unless it costs too much specificity.** The win doesn't count if that prompt's strict specificity is more than **10 points** lower, which means **4 or more** of the 39 non-referable images (4/39 = 10.3 points). Then go to step 4.
4. **Tie, or the win didn't count:**
   - the higher strict specificity wins;
   - if still tied, the lower ungradable rate wins;
   - if still tied, **v2**, because it has an evaluation record.
5. **Cost.** Cost per call is reported but doesn't decide, unless the winner costs more than **3×** the other per call. Then the owner decides.

## What the report must show
- Per prompt: strict sensitivity and specificity with counts, the ungradable rate, errors, and mean cost and latency per call.
- **Paired comparison, per class.** The discordant pairs, an exact McNemar test (two-sided), and the paired difference with a 95% confidence interval.
- **A plain statement of uncertainty.** With 64 referable images, a difference of a few points is noise. The rule acts on the point estimate, so that the choice is made at all, but no one may claim from this run that one prompt is "more accurate".

## After the decision
1. **Freeze** the winner: record the commit SHA of its prompt and few-shot files in `docs/NOTES.md`.
2. **The owner alone** changes `PROMPT_VERSION` in Vercel, then checks `model_version` with a **fresh non-patient photo** (a repeated photo replays the old result).
3. **Before any accuracy claim:** confirm the winner on a **different** labelled dataset against the full pass bar:
   - at least 100 scored referable and 100 scored non-referable images;
   - sensitivity ≥ 90% and specificity ≥ 80%;
   - all non-fundus controls UNGRADABLE;
   - zero errors;
   - both eyes of a patient in the same split;
   - ophthalmologist sign-off.
