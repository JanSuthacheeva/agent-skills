# Check of `design-code` v0.11 with archify-rendered review pages

Claude Code 2.1.345, `claude-opus-5-5` at medium effort, 3 scenarios, 1 run
per scenario, 11 December 2026. A follow-up to the
[v0.6 evaluation](README.md), which remains the main result.

## Question

v0.11 writes each review page as Markdown in archify's explainer draft
format and renders it with `archify finalize`, in place of a hand-written
HTML page. The check asks two things: do the rendered pages meet the
requirements for publishing as a claude.ai Artifact, and did the judged
quality of the plans hold?

## Setup

Only `design-code` ran, once per scenario, with the
[archify](https://github.com/tt-a1i/archify) skill 3.3.5 installed next to
it and the output rules in [`configs.json`](../../configs.json). The other
three methods were not rerun: their iteration-6 runs (the v0.6 evaluation's
run 1) were linked in. The grader ([`grader.md`](../../grader.md)) and the
blind judge ([`judge.md`](../../judge.md)) are the same as in v0.6, both
`claude-sonnet-5-5`, and the judge scored all four plans per scenario
afresh. Judges and graders read the archify draft of each page, not the
rendered HTML, which is mostly archify's runtime.

## Results

**Pages.** All six pages passed [`check_pages.py`](../../check_pages.py):
each was rendered by archify with a passing receipt, in the clean style,
with no external scripts, styles or fonts, at 1.1 to 2.1 MB against the
16 MiB Artifact limit. No run fell back to a hand-built page. All 79
`file:line` and draft source citations resolve in the repositories.

**Table 1.** Judge score (of 40) and rank of `design-code` per scenario, v0.11 in this check against v0.6 in iteration-6 run 1.

| Scenario | v0.11 score | v0.11 rank | v0.6 score | v0.6 rank |
|---|---|---|---|---|
| `takumi-weekly-goals` (private) | 35 | 1 | 35 | 2 |
| `clickup-status-command` | 36 | 1 | 36 | 2 |
| `mdterm-bookmarks` | 37 | 1 | 34 | 2 |
| Mean | 36.0 | 1.0 | 35.0 | 2.0 |

**Table 2.** Judge score (of 40) of the other methods' iteration-6 run 1, judged again in this check.

| Scenario | `feature-dev` | `superpowers` | `plain` |
|---|---|---|---|
| `takumi-weekly-goals` | 32 | 26 | 31 |
| `clickup-status-command` | 34 | 29 | 24 |
| `mdterm-bookmarks` | 32 | 34 | 26 |

**Table 3.** Assertions and resource use of `design-code` per run, mean over the three scenarios.

| Measure | v0.11 | v0.6 (iteration-6 run 1) |
|---|---|---|
| Assertions passed | 26/27 | 26/27 |
| Cost (USD) | 1.96 | 3.06 |
| Tokens excl. cache reads | 146,000 | 221,000 |
| Output tokens | 38,000 | 75,000 |
| Duration (min) | 6.4 | 11.3 |

The one failed assertion in this check is the one v0.6 failed most often:
in `clickup-status-command` the plan decided against a confirmation
prompt without asking or listing it as an assumption.

## Interpretation

The rendered pages meet the Artifact requirements with a wide margin, and
the judged quality did not drop: v0.11 ranked first in all three
scenarios, where v0.6 ranked second in each, and its judge notes name the
same strengths as before (typed signatures, numbered call chains with
error paths, a task checklist). At one run per scenario this rules out a
large regression; it does not show an improvement. Differences of one to
three points are within the judge's spread: `feature-dev`'s unchanged
plans scored 2.3 points lower than when they were judged in v0.6.

Two further confounds limit the comparison. The judge saw the v0.11 pages
as Markdown drafts and every other plan as HTML, so it could tell the
formats apart, and v0.11 differs from v0.6 in more than its page
rendering. The lower cost and duration likely come in part from the
draft format: the agent writes compact Markdown and archify supplies the
layout, where v0.6 wrote every page's HTML itself.

## Reproducibility

```sh
# iteration-7: link the other methods' iteration-6 runs in, then
CONFIGS=design-code evals/design-code/run_iteration.sh <run-dir> 1 3
for run in <run-dir>/eval-*/design-code/run-1; do
  python3 evals/design-code/check_pages.py "$run"
  python3 evals/design-code/check_citations.py "$run" > "$run/citations.json"
done
# grade every run with grader.md, then
python3 evals/design-code/blind.py <run-dir> 1 0
```
