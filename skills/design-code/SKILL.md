---
name: design-code
description: >-
  Plans the code design of a feature or change before any code is written:
  investigates the codebase, compares implementation approaches in an
  HTML review page for the user to pick from, then lays out every class, method
  signature, data structure and call chain with diagrams - no function
  bodies - and saves a Markdown plan ending in a task checklist. Use whenever
  the user asks to plan an implementation, design the code for a feature,
  figure out how something should be structured, which classes or methods
  are needed, or wants to discuss the design before any code is written,
  even if they just say "plan this" or "how would we build X". Not for
  product specs or trivial one-file changes.
compatibility: >-
  Renders review pages with the archify skill when it is installed,
  otherwise builds them by hand; publishes them as claude.ai Artifacts
  where an Artifact tool exists (Claude Code), otherwise opens the local
  HTML.
  Tested in Claude Code with Claude Opus 5.5 at medium effort, see
  https://github.com/JanSuthacheeva/agent-skills/tree/main/evals/design-code/results/claude-code
metadata:
    author: Jan Suthacheeva
    version: "0.11"
---

Produce a code design the user can discuss and correct before any code
exists. The design is about structure: which units exist, what they are
called, what their signatures are, and in what order they call each other
when something happens. It is not an implementation - method bodies are
deliberately left out so the discussion stays on the shape of the code,
where changes are still cheap.

The work has four phases. Phases 2 and 3 each end at a human decision;
do not skip ahead of it. Copy this checklist and tick it off as you go:

```
- [ ] 1. Investigate the codebase
- [ ] 2. Approaches page - the user chose one
- [ ] 3. Implementation page - the user approved it
- [ ] 4. Persist the Markdown plan
```

## 1. Investigate

A design that ignores how the codebase already works is wrong even if it
is clean in isolation, so earn the right to propose one first.

- Find the entry points the feature hangs off (routes, commands, key
  handlers, jobs, events, CLI flags) and trace one or two similar existing
  features end to end. The closest sibling feature is the best template for
  naming, layering and wiring.
- Collect the conventions the design must follow: layering and where logic
  lives, naming patterns (suffixes like `Service`, `Repository`, `DTO`,
  module and file naming), how dependencies are injected, how errors are
  represented and surfaced, how data crosses boundaries, how things are
  tested. Read project rule files (`CLAUDE.md`, `AGENTS.md`, `.claude/rules/`,
  lint configs) - they state conventions the code only implies.
- Note what already exists that the feature can reuse, and what will have
  to change.
- For wide sweeps, dispatch Explore subagents in parallel and read the key
  files yourself. Keep `file:line` references for every claim you will
  make; the pages cite them.

If a requirement is ambiguous in a way that changes the design (not a
detail you can decide and flag), ask before phase 2. Keep it to the
questions that matter.

Sort every decision you would otherwise make on the user's behalf by
what it costs to reverse once the code ships:

- **Ask** when it is expensive to undo or the user will notice it
  immediately: what is stored, where and in what format, and what stored
  data must keep working through (edits, renames, upgrades); the public
  surface (commands, flags, key bindings, endpoints, payloads); and how
  a state-changing action behaves for the user. These are questions, not
  assumptions - ask them before phase 2 when they decide the approach,
  otherwise as open questions on the implementation page.
- **Assume** when it is cheap to change later: internal naming, an edge
  case with an obvious answer, a default the user can override. These go
  on the assumptions list, so no decision is made silently.

When unsure which side a decision falls on, ask.

## 2. Approaches - the user decides

Present two or three approaches that differ in structure, not in naming:
where the logic lives, what owns the state, sync vs async, a new
abstraction vs extending an existing one, which layer is responsible. If
only one approach is sensible, say so and show the alternatives you
rejected and why, rather than inventing strawmen.

Build a review page, `<slug>-approaches` (see Review pages below). It only has to
support one decision, so keep it lean - roughly a screen per approach,
not a mini design doc. For each approach show:

- The idea in two or three sentences.
- One small component diagram: which units exist and how they connect,
  marking new, modified and existing units distinctly. Signatures,
  data shapes and call sequences belong on the implementation page.
- What it touches (files/modules), and how well it fits the conventions
  found in phase 1, with citations.
- Costs as visibly as benefits: complexity, coupling, migration,
  testability, performance, what it makes harder later.

Put a short "What exists today" section first so the user can check your
understanding of the codebase. End with your recommendation and why.

Show it to the user and ask them to choose. Answer their follow-up
comments and questions until they have chosen. The chosen approach may be a mix - take what
they say literally.

## 3. Implementation page - the user reviews

Now design the chosen approach in full. Write signatures in the codebase's
own language and syntax, following its conventions exactly, but with no
bodies (`;`, `{ ... }`, `todo!()` or the language's equivalent). Every name
is a proposal the user will judge, so choose names that say what the thing
does in the codebase's vocabulary.

Build the implementation page as a new review page,
`<slug>-implementation`. It holds the design and its code-level
detail on one page, with these sections:

1. **Decision recap** - the chosen approach in two sentences, and what was
   explicitly decided in phase 2.
2. **Structure overview** - one diagram of every unit involved, grouped by
   layer or module, new / modified / existing marked distinctly, arrows for
   dependencies.
3. **Units** - one card per class, module, struct or file:
   - file path, layer, new or modified
   - responsibility in one sentence (if it needs "and", question the split)
   - injected dependencies / collaborators
   - public methods with full typed signatures, each with a one-line
     description of what it does and what it returns or throws
   - for modified units, only the added or changed members, and what
     changes about existing ones
4. **Data** - new or changed DTOs, value objects, enums, models, schema or
   migrations, with fields and types. Show which boundary each one crosses.
5. **Call chains** - the heart of the design. For each trigger (a user
   action, request, command, event, job, key press) a sequence diagram of
   the calls in order, from the entry point down to persistence or output
   and back. Under each diagram, a numbered list of the same steps as
   `Caller -> Callee::method(args): Return`. Include the error paths: what
   fails where, what is thrown or returned, which layer handles it, and
   what the user ends up seeing. Draw error paths in the diagram too, but
   visually secondary to the happy path.
6. **Conventions followed** - the patterns the design copies, each with the
   `file:line` of the existing code it mirrors. Call out any place the
   design deviates from a convention and why.
7. **Test seams** - briefly, which units get tested at which level and
   what gets faked. One line per unit is enough.
8. **Assumptions** - the cheap-to-reverse behaviours the design decides
   without the user having said so (see phase 1), one line each, so the
   user can confirm or overturn them at a glance. Keep it to the eight or
   so that matter most; a long list hides the one worth objecting to. An
   assumption that turns out to be expensive to reverse is an open
   question instead.
9. **Open questions** - the expensive-to-reverse decisions from phase 1
   that are still open, and design choices you could not settle alone,
   each with your recommended answer, numbered so the user can answer
   them in one reply.

Keep the diagrams one concept each: the overview shows topology, each call
chain shows one trigger. A dense everything-diagram is harder to review
than several small ones.

Before serving, check the design against itself: every method in a call
chain exists on a unit card with the same signature, every unit on a card
appears in the overview, every DTO used in a signature is defined in Data
or already exists. Mismatches here are what makes a design review go in
circles.

Show it and iterate on the user's replies and comments. Apply all
changes from one round of feedback to the page's Markdown in a single
message, as parallel edits, then render once and republish once:
every separate tool call re-reads the whole conversation, so many
sequential small edits cost more than the page itself. Rewrite the
Markdown only when the changes touch most of it. Rename consistently everywhere, remove
resolved open questions and fold the answer into the design. Continue
until the user approves.

## 4. Persist

Once approved - not before - write the design as a Markdown plan, in one
go, so a later implementation session can follow it without the page.
Use the project's existing plan location if it has one (`docs/plans/`,
`.claude-bw/plans/`, or wherever earlier plans live), otherwise
`docs/plans/<YYYY-MM-DD>-<slug>.md`. If a hook or project rule rejects
that path, use the location it asks for and mention it.

The page stays the review surface; the Markdown only carries what an
implementation session needs, so do not copy the page into it. Link the
implementation page at the top (its Artifact URL or local path), then: the decision in a few lines, units
with their paths and signatures in fenced code blocks, data structures,
call chains as numbered `Caller -> Callee::method(args): Return` steps
including error paths, test seams, the assumptions, and any decisions
made during review. Leave out the diagrams, the rationale prose and the
convention citations.

End the plan with a `## Tasks` section: the order to build the design in,
as plain `- [ ]` checkboxes the implementation session ticks off as it
goes. Progress trackers read every checkbox in the file, so use them
nowhere else in the plan.

- One checkbox per task, in dependency order, each leaving the code
  compiling with its tests passing.
- Name the units and methods it builds, as they appear in the plan, and
  the tests that prove it, e.g. `- [ ] Add CsvExporter::export(rows) with
  unit tests for quoting and empty input`.
- Keep the list flat. Beyond about ten tasks, group them under `###`
  milestone headings instead of nesting checkboxes.
- End with a task for the end-to-end check: running the feature the way
  a user would.

Tell the user where the plan file is and link the implementation page. Do
not start implementing unless asked.

## Review pages

Write each page as Markdown first, then render it to HTML. Reread and
edit only the Markdown, never the HTML.

- **archify installed** (the archify skill is among your skills): write
  `<slug>-<page>.archify.md` and render it as
  [references/archify-pages.md](references/archify-pages.md) describes.
- **Otherwise:** write `<slug>-<page>.md` with the same sections, then
  hand-build `<slug>-<page>.html` from it. With an Artifact tool, load
  the `artifact-design` skill (and `artifact-diagramming` for the
  diagrams) before the first page. Follow the user's own design system
  when their instructions name one.

Deliver the page the way your harness allows:

- **Artifact tool available (Claude Code):** keep the files in the
  scratchpad directory and publish the HTML from its file, so its bytes
  never pass through the conversation. Republish the same artifact on
  every update, so its link stays the same. Give the user the link; they
  answer in the chat or as comments on the page.
- **Otherwise:** keep the files in `.design-code/` in the project, and
  add `.design-code/` to the repository's exclude file if it is not
  there yet (`git rev-parse --git-path info/exclude` names it; in a
  worktree `.git` is a file, not a directory).
  Open the HTML with the system opener (`open`, `xdg-open` or `start`),
  or give its absolute path if there is none. The user answers in the
  chat.

Either way, keep pages readable at phone width.
