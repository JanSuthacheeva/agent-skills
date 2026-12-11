# Review pages with archify

Each review page is an archify explainer draft, `<slug>-<page>.archify.md`,
rendered to `<slug>-<page>.html` by `archify finalize`. The draft is the
page's source of truth: reread and edit only the draft, never the HTML,
which is mostly archify's runtime and far too large to read.

## Before the first draft

Read archify's `references/explainer-authoring.md` once, in the archify
skill's directory. You do not need archify's whole `SKILL.md`.

The draft grammar is narrower than Markdown. These break `finalize`:

- `###` headings - every section is a `##` panel; use a bold line for a
  sub-heading.
- Nested lists and raw HTML, including `<...>` in a fence title.
- A `@sequence` message from a participant to itself. When a method
  calls another on its own object, fold that call into the next message
  and name it in the step's detail.
- Two panels with the same ID; give every panel an explicit, specific
  `{#id}` such as `{#open-questions}`, not `{#open}`.

Start every draft with the `#` title, a conclusion paragraph, then:

```md
@answer scope="<what the design covers>"
@meta locale=en style=clean
@source <id> title="<what it shows>" path=<repo-relative path> lines=<a>:<b>
```

Always `style=clean`, even when the user's instructions name a design
system: archify pages take archify's look. Declare one `@source` per
cited code range and cite it in the text as `[](source:<id>)`; it shows
the committed lines on hover. A file that exists only in the working
tree has no committed lines: cite it as plain `path:line`.

## Approaches page

- Conclusion: the recommendation and why, in two or three sentences.
- `## What exists today` - prose or `@facts`, each claim with a source.
- One panel per approach: the idea, one `@architecture` with
  `role frontend | New`, `role backend | Modified` and
  `role external | Existing` rows, then a table of what it touches, its
  fit with the conventions (with sources) and its costs.
- Close with `@callout level=open-question` asking the user to choose.

## Implementation page

| Section | In the draft |
| --- | --- |
| Decision recap | The conclusion paragraph and its list of decisions, plus `@answer scope` |
| Structure overview | One `@architecture` with the New, Modified and Existing role rows |
| Units | One panel: a bold line per unit (path, layer, new or modified, responsibility, collaborators), then a fence titled with its path, such as ```` ```rust title="src/viewer.rs - new functions" ````, holding the typed signatures, a one-line comment per method |
| Data | Fences with fields and types; `@erd` when the schema changes; a table of which boundary each crosses. When nothing changes, one sentence saying so |
| Call chains | One panel per trigger: a `@sequence` with error messages marked `dashed`, then `@steps` rows (`id \| title \| detail \| diagram-id \| node`) whose detail holds `Caller -> Callee::method(args): Return`, error paths included |
| Conventions followed | A table of pattern and `[](source:<id>)` |
| Test seams | A table of unit and test |
| Assumptions | An ordered list |
| Open questions | An ordered list, each with your recommended answer |

## Render

```sh
node <archify-skill-dir>/bin/archify.mjs finalize explainer \
  <slug>-<page>.archify.md <slug>-<page>.html --repo-root <repo> --json
```

Run it after every round of draft edits, once. A pass writes the page and
`<slug>-<page>.finalize.json` beside it.

When you publish the page as a claude.ai Artifact, expect two warnings
and leave them: the page has no `claude:search` meta tag, and archify's
Export menu does nothing in the Artifact viewer. Editing the rendered
HTML breaks archify's integrity check.

## When finalize fails

The compact output names the failed gate; the line number is under
`subject.line` in the `.finalize.json` receipt. Fix that line in the
draft and rerun the same command. Writing warnings still pass; fix each
with the repair it names when that keeps the meaning, and rerun.

Past archify's repair limit, write the page as plain Markdown, hand-build
the HTML from it as `SKILL.md` describes, and tell the user in one line
that archify could not render it.
