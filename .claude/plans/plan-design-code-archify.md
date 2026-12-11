# Plan: design-code renders its review pages with archify

Implementation page: https://claude.ai/artifact/Qee59vXicUywpumCwVEBnr
Approaches page: https://claude.ai/artifact/XFK8SS8FJNMWQaPJW5vRbm

## Decision

Approach E. design-code writes each review page (approaches, implementation) as
Markdown in archify's explainer draft format first; that Markdown is the source of
truth the agent rereads and edits, and graders and judges read. A separate render step
runs `archify finalize explainer`. The agent never reads the rendered HTML (0.7-1.6 MB,
mostly archify runtime).

- archify's **clean** style (`@meta style=clean`) on every archify page; it replaces the
  jasu.dev design system for these pages.
- Claude Code (an Artifact tool exists): publish the rendered HTML as a claude.ai
  Artifact from the file, so its bytes never enter the conversation; republish the same
  artifact on every update. The user answers in chat or as Artifact comments.
- Any other harness: render into `.design-code/` in the project and open the HTML with
  the system opener (`open`, `xdg-open`, `start`). No lavish. The user answers in chat.
- Without archify: plain Markdown with the same sections, then a hand-built HTML page
  from it, delivered the same way. lavish is gone from design-code entirely.

Verified facts (probes, 2026-12-11, archify 3.3.5):

- An archify explainer is one self-contained HTML file: no external scripts, styles,
  fonts or fetches. 0.7 MB with one diagram, about +0.37 MB per native diagram; 16 MiB
  Artifact limit. Published fine as an Artifact.
- archify's Export menu (PNG, print) does nothing in the Artifact viewer (downloads are
  blocked). Left as is.
- Draft grammar is restricted: `##` panels only (no `###`), flat lists, tables, fences,
  `@` blocks, no raw HTML. `<...>` in a fence title fails. A `@sequence` message from a
  participant to itself fails. The panel ID `open` failed as a duplicate. The four-diagram
  limit in archify's guide is not enforced (nine passed).
- `finalize`'s compact stdout omits line numbers; the `*.finalize.json` receipt has them
  under `subject.line`.
- Text extracted from a rendered page with `page_text` (scripts stripped) is about 2.3 KB
  for a three-panel page - readable for the simulated user.

## Units

### `skills/design-code/SKILL.md` (modified)

- `compatibility`: "Renders review pages with the archify skill when it is installed,
  otherwise builds them by hand; publishes them as claude.ai Artifacts where an Artifact
  tool exists (Claude Code), otherwise opens the local HTML." Keep the tested-in line.
- `version: "0.11"`.
- Phase 3, feedback rounds: edit the Markdown, render once, republish once.
- Phase 4: link the implementation page (Artifact URL or local page path) at the top of
  the plan.
- `## Review pages` rewritten:
  - Write each page as Markdown first; reread and edit only the Markdown, never the HTML.
  - archify installed (the archify skill is among your skills): write
    `<slug>-<page>.archify.md` following `references/archify-pages.md`.
  - Otherwise: write `<slug>-<page>.md`, then hand-build `<slug>-<page>.html` from it
    (keep today's guidance for hand-built pages: artifact-design / artifact-diagramming
    under Claude Code, the user's own design system when their instructions name one).
  - Deliver with an Artifact tool: files in the scratchpad, publish from the file, same
    artifact on update, give the link.
  - Deliver otherwise: files in `.design-code/` in the project (add `.design-code/` to
    the exclude file `git rev-parse --git-path info/exclude` names, once if missing), open with the system opener, give the absolute
    path if none exists, the user answers in chat.
  - Phone-width readability stays.

### `skills/design-code/references/archify-pages.md` (new)

Read only on the archify path. Sections:

```md
## Before the first draft    read archify's references/explainer-authoring.md once
                             (not archify's whole SKILL.md); grammar limits above
## Approaches page           What exists today -> facts/prose with @source; each approach
                             -> a panel with idea, one @architecture (role rows New,
                             Modified, Existing), touches/fit/costs table;
                             recommendation in the conclusion; closing
                             @callout level=open-question asking for the choice
## Implementation page       nine-section mapping (below)
## Render                    node <archify-skill-dir>/bin/archify.mjs finalize explainer
                             <draft> <page>.html --repo-root <repo> --json
## When finalize fails       read subject.line in <page>.finalize.json, fix that line,
                             rerun; past archify's repair limit, write plain Markdown,
                             hand-build the page and say so in one line
```

Implementation mapping:

1. Decision recap -> the conclusion paragraph and its reason list, plus `@answer scope`.
2. Structure overview -> `@architecture` with role rows New, Modified, Existing.
3. Units -> one `Units` panel: a bold line per unit (path, layer, new/modified,
   responsibility, collaborators), then a fence titled with its path holding the typed
   signatures, one-line comments per method.
4. Data -> fences with fields and types; `@erd` when the schema changes; a table of what
   crosses which boundary.
5. Call chains -> one panel per trigger: `@sequence` with error messages as `dashed`,
   then `@steps` as `Caller -> Callee::method(args): Return`, error paths included.
6. Conventions -> table of pattern and `[](source:id)` with `@source ... lines=a:b`
   (shows the committed lines on hover); working-tree-only files as plain `path:line`.
7. Test seams -> table of unit and test.
8. Assumptions -> ordered list.
9. Open questions -> ordered list, each with its recommended answer.

Added after the end-to-end check: how to fold a self-call into the next `@sequence`
message, the fence-title syntax, `@steps` row columns, a Data panel with no changes,
that writing warnings still pass but get fixed, the two expected Artifact publish
warnings (no `claude:search` tag, inert Export), and that `style=clean` holds even when
the user's instructions name a design system.

### `evals/design-code/check_pages.py` (new)

```python
ARTIFACT_LIMIT = 16 * 1024 * 1024

class PageReport(TypedDict):
    page: str            # path relative to the checked root
    archify: bool        # a passing finalize receipt names this page
    style: str | None    # @meta style in the draft, expected "clean"
    bytes: int
    external: list[str]  # expected []
    fits: bool           # bytes <= ARTIFACT_LIMIT

def rendered_pages(root: Path, passing: bool = True) -> dict[Path, Path]: ...
    # page HTML -> its draft, from every *.finalize.json under root (status "pass" only
    # when passing; run_trial passes False so a failed re-render keeps the last page);
    # both resolved by basename in the receipt's own directory
def external_loads(html: str) -> list[str]: ...
    # http(s) URLs in src=, <link href=> and CSS url(); plain <a href> excluded
def page_report(page: Path, draft: Path | None) -> PageReport: ...
def main() -> None: ...
    # check_pages.py <run_dir>: checks <run_dir>/outputs/files, prints
    # {"pages": [PageReport], "ok": bool} and writes <run_dir>/pages.json
```

### `evals/design-code/run_trial.py` (modified)

```python
SKILL_SOURCES["archify"] = Path.home() / ".claude" / "skills" / "archify"

def changed_files(repo: Path, base: str) -> dict[str, float]: ...
    # rendered pages (rendered_in(repo, rels)) pass the MAX_COLLECT_BYTES cap
def rendered_in(repo: Path, rels: list[str]) -> set[Path]: ...
    # rendered_pages() over the folders of the changed .html files only
def output_rules(cfg: dict) -> str: ...      # cfg.get("output_rules", OUTPUT_RULES)
def run_executor(message, session, cfg, repo) -> dict: ...
    # --append-system-prompt output_rules(cfg)
def collect_outputs(repo: Path, base: str, outputs: Path): ...
    # full copies under files/ as today; flat copies skip rendered HTML (keep the draft)
```

- The simulated user's `artifacts` leave out `*.archify.md` drafts and include rendered
  pages via `page_text` (what a reader sees).
- `touched_code` leaves out `.design-code/`, as it does `.lavish/`.

### `evals/design-code/configs.json` (modified)

```json
"design-code": {
  "invoke": "/design-code {task}",
  "skills": ["archify", "design-code"],
  "plugins": [],
  "output_rules": "Write the review pages and the Markdown plan under .design-code/ (this location overrides any other plan location). Do not open any page or browser. When you need a decision or input from the user, ask in your reply and end your turn. Do not implement any code."
}
```

Other configs unchanged.

### `evals/design-code/check_citations.py` (modified)

```python
DRAFT_SOURCE = re.compile(r"path=([\w./-]+) lines=(\d+):(\d+)")
def citations(outputs: Path): ...   # yields CITATION and DRAFT_SOURCE matches
```

### `evals/design-code/blind.py` (modified)

Copies `*.archify.md` as `page-N.archify.md`; they are not counted as `plan-N.md`.
Leaves out the `.md` source of a hand-built page (same stem as an `.html`). Exits before
writing anything when any selected scenario already holds a `verdict.json`.

### `evals/design-code/grader.md`, `evals/design-code/judge.md` (modified)

State that a review page may come as the Markdown it was rendered from.

### `evals/design-code/export_results.py` (modified)

`export_run` also copies `pages.json` when present.

### `evals/design-code/results/claude-code/archify-check.md` (new)

Hand-written after the paid runs: setup, per-scenario judge scores and assertion counts
against the other methods' iteration-6 run-1, cost, `pages.json` outcome. The v0.6
README stays the headline.

### `README.md` (modified)

design-code row: archify-rendered pages (Artifacts in Claude Code, local HTML
elsewhere), link to `archify-check.md`. Install note: archify optional, lavish dropped.

## Call chains

Show or update a page (archify path):

1. agent writes or edits `<slug>-<page>.archify.md`
2. agent -> archify `finalize explainer(draft, page.html, --repo-root repo)`: receipt
   - error: diagnostic -> agent reads `subject.line` in the receipt, fixes, reruns; past
     archify's repair limit -> plain Markdown + hand-built page, one line to the user
3. Claude Code: agent -> `publish_files(index.html <- page.html, slug?, base_version?)`:
   url, version
   - error: version conflict -> re-read the live version, retry
4. other harness: agent -> `open | xdg-open | start(page.html)`
   - error: no opener -> give the absolute path
5. user answers in chat (or Artifact comment) -> agent edits the Markdown -> step 2

Eval trial turn:

1. run_trial -> `changed_files(repo, base)`: rendered pages kept over the size cap
2. run_trial -> `page_text(page.html)` for the simulated user; drafts left out
3. collect_outputs -> `rendered_pages(repo)`: full copies in `outputs/files/`, flat
   copies are drafts and plans only
4. `check_pages.py <run>` -> `pages.json`; `check_citations.py` counts draft sources
5. grader and `blind.py` -> judges read drafts and plans; a run without receipts shows
   `archify: false`

## Test seams

- `check_pages.py`: run on a probe archify page (archify true, clean, no external) and on
  an iteration-6 hand-built run (archify false).
- `check_citations.py`: run on a draft with `@source ... lines=` rows.
- `run_trial.py`, `configs.json`, `SKILL.md`, reference: the paid design-code trials.

## Assumptions

1. design-code takes the archify path when the archify skill is among the agent's skills.
2. The agent reads archify's `explainer-authoring.md` once, not archify's whole SKILL.md.
3. Drafts pass `--repo-root`; working-tree-only files are cited as plain `path:line`.
4. After archify's repair limit, design-code falls back to the hand-built page and says so.
5. No `claude:search` tag is added (editing finalized HTML breaks archify's check).
6. archify's Export menu stays, inert in the Artifact viewer.
7. The simulated user reads the rendered page's text, not the draft.
8. Other methods keep today's output rules and their stored iteration-6 runs.

## Decisions made in review

- Markdown first in archify's format (E), not free-form Markdown translated later (D).
- Clean style, not editorial.
- No lavish anywhere in design-code; other harnesses open plain local HTML.
- Paid runs: one design-code run on each of the three scenarios (about 15 USD), with
  `CONFIGS=design-code` and the other methods' iteration-6 runs linked in.
- Results: v0.6 report stays the headline plus `archify-check.md`.
- Page folder outside Claude Code: `.design-code/`, excluded via the repository's exclude file
  (`git rev-parse --git-path info/exclude`, which also works in worktrees).
- If auto mode blocks the eval runner, stop and say so; do not work around it.

## Tasks

- [x] Add `skills/design-code/references/archify-pages.md` with the grammar limits, both page mappings, render command and failure handling
- [x] Rewrite `## Review pages` in `skills/design-code/SKILL.md`, update compatibility, phase 3 feedback rounds, phase 4 page link, version 0.11
- [x] Update `README.md`: design-code row and install note (archify optional, no lavish)
- [x] Add `evals/design-code/check_pages.py` (`rendered_pages`, `external_loads`, `page_report`, `main`) and run it on a probe archify page and an iteration-6 run
- [x] Extend `check_citations.py` with `DRAFT_SOURCE` and run it on a draft with sources
- [x] Update `run_trial.py` (`SKILL_SOURCES`, `output_rules`, `changed_files`, `collect_outputs`, simulated-user artifacts) and `configs.json` (design-code: archify, `output_rules`)
- [x] Update `blind.py`, `grader.md`, `judge.md` and `export_results.py` (`pages.json`) for drafts as pages
- [x] Run the paid trials: iteration-7 with the other methods' iteration-6 runs linked in, `CONFIGS=design-code`, one run on each scenario; grade, run `check_pages.py`, blind-judge run 1
- [x] Write `evals/design-code/results/claude-code/archify-check.md` and link it from the README row
- [x] End to end: run design-code in Claude Code on a small request; both pages render clean from archify Markdown, publish as Artifacts and open on the phone; repeat once with archify hidden to see the hand-built fallback
- [x] Review: `blind.py` leaves out the Markdown source of a hand-built page (`<slug>-approaches.md` or `<slug>-implementation.md` with a same-stem `.html`), so it is not judged as a plan; check on a fake fallback run
- [x] Review: keep the last rendered page visible to the simulated user when a later render fails: `rendered_pages(root, passing=True)`, with `run_trial.rendered_in` passing `passing=False`; check with a fake failing receipt
- [x] Build: `blind.py` refuses to clear a scenario that already holds a `verdict.json` (rerunning it during this build deleted the iteration-7 verdicts, restored from the judge transcripts); check by rerunning on iteration-7

## Review

Reviewed twice: the branch up to c2fa261, then the decision and build commits after it
(c2fa261..ea151c7).

**Fixed**

- The skill told the agent to add `.design-code/` to `.git/info/exclude`; in a git
  worktree `.git` is a file, so that path does not exist (shown in this worktree). It now
  names the file via `git rev-parse --git-path info/exclude` - 6104a5a.
- The reproduction steps in `archify-check.md` (and the v0.6 README and its `report.md`
  template) ran `check_pages.py`, `check_citations.py`, `blind.py` and
  `export_results.py` directly; none is executable, so each failed with "permission
  denied". They now run with `python3` - ef1e8be.
- `blind.py`'s verdict guard ran inside the scenario loop, so a verdict in a later
  scenario stopped the script only after it had cleared and rewritten the earlier ones
  (shown on a scratch iteration: a file in eval-1's blind folder was gone after the
  refused run). It now checks every selected scenario before writing anything; the
  scenario filter still lets an unjudged scenario be blinded next to a judged one -
  8c02ae1.

**Open**

- None. Both open items of the first review were decided and built (tasks above):
  hand-built page sources stay out of the blind plans (checked on a fake fallback run:
  `<slug>-approaches.md` with a same-stem `.html` is dropped, a lone one is still a plan),
  and a page whose last `finalize` failed stays in `changed_files` and out of the flat
  outputs (checked on a fake repo with a 1.5 MB page and a failing receipt).
  `check_pages.py` still counts only passing receipts, so such a page reports
  `archify: false` there, which is the right verdict for a page whose last render failed.

**Where to look**

1. `evals/design-code/run_trial.py` `changed_files()` -> `rendered_in()` ->
   `check_pages.rendered_pages(passing=False)`: which files the simulated user and the
   collected outputs see, now that any receipt, not only a passing one, lets a page past
   the size cap.
2. `skills/design-code/SKILL.md` `## Review pages` with
   `references/archify-pages.md`: the agent-facing instructions, the part users run.
3. `evals/design-code/blind.py` `main()`: the verdict guard and how drafts, hand-built
   page sources and plans are split for the judge.

`grader.md`, `judge.md`, `export_results.py`, `check_citations.py`, `configs.json` and the
README rows are routine.

**Checks**

No test suite, linter or type checker. First round: `check_pages.py` and
`check_citations.py` rerun on copies of the three iteration-7 runs: all six pages
archify, clean, no external loads; 79/79 citations resolve. Second round: `blind.py`,
`rendered_pages()`, `changed_files()` and `collect_outputs()` run on scratch fixtures
only; `blind.py` compiles at 8c02ae1. The `security-review` skill ran both rounds (on
`main...HEAD`, then on the evals diff since c2fa261): no findings. The first round's fixes
were re-reviewed in the same context; the guard fix (8c02ae1) by a separate agent.
