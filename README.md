# Squad Skills

**Model-agnostic, host-portable skills for the
[squad](https://github.com/cowdogmoo/squad) ecosystem.**

[![License](https://img.shields.io/github/license/CowDogMoo/squad-skills?label=License&style=flat&color=blue&logo=github)](https://github.com/CowDogMoo/squad-skills/blob/main/LICENSE)
[![Pre-Commit](https://github.com/CowDogMoo/squad-skills/actions/workflows/pre-commit.yaml/badge.svg)](https://github.com/CowDogMoo/squad-skills/actions/workflows/pre-commit.yaml)
[![Validate Skills](https://github.com/CowDogMoo/squad-skills/actions/workflows/validate-skills.yaml/badge.svg)](https://github.com/CowDogMoo/squad-skills/actions/workflows/validate-skills.yaml)

---

## Overview

The skills sibling to
[squad-agents](https://github.com/cowdogmoo/squad-agents). A skill is a
directory with a `SKILL.md` — a name, a one-line description, and a
body of instructions — plus optional `scripts/`, `references/`, and
`evals/`. The host reads the description to decide when to invoke the
skill, then follows the body, loading scripts and references only when
the body points at them.

Skills here are:

- **Model-agnostic.** The body is plain markdown — no model-specific
  prompt syntax. Anything that can read markdown and call MCP tools
  can run them.
- **Host-portable.** Each skill resolves the right MCP tool names from
  whatever host it lands in (squad runners, IDE integrations, desktop
  hosts) instead of hard-coding one host's tool surface.
- **Bounded.** Every skill states its objective and guardrails up
  front — what counts as done, and what counts as "stop and ask".
- **Tested.** Every skill ships `evals/evals.json`: realistic prompts
  with checkable expectations, run with and without the skill loaded
  (see [Testing a Skill](#testing-a-skill)).

## Quick Start

### As a Claude Code plugin

This repo is a Claude Code plugin (`.claude-plugin/plugin.json`),
registered in the `cowdogmoo` marketplace hosted by
[squad-agents](https://github.com/cowdogmoo/squad-agents). The
squad-agents plugin declares this one as a dependency, so installing
squad-agents installs squad-skills with it:

```text
/plugin marketplace add cowdogmoo/squad-agents
/plugin install squad-agents@cowdogmoo
```

For the skills without the agents, install just this plugin from the
same marketplace:

```text
/plugin install squad-skills@cowdogmoo
```

The music skills (Quad Cortex, Guitar Pro, transcription, Ableton) ship
once, in the separate `cowdogmoo-music` plugin from this repo's own
`cowdogmoo-skills` marketplace, so squad-agents users do not carry their
descriptions:

```text
/plugin marketplace add CowDogMoo/squad-skills
/plugin install cowdogmoo-music@cowdogmoo-skills
```

Plugin `version` is pinned, so CI requires a bump in every plugin
manifest whenever a skill or manifest changes.

Each release is tagged `<plugin-name>--v<version>` (for example
`squad-skills--v0.8.20` and `cowdogmoo-music--v0.8.20`), the form Claude
Code resolves dependency version ranges against. The Release Tags
workflow creates the tags from each plugin's `version` when a bump lands
on `main`; never move or delete one.

### Gemini CLI and Codex

The SKILL.md format is the open [Agent Skills](https://agentskills.io)
standard, so these skills also load in Gemini CLI, Codex, and any other
adopter. `.agents/skills/` at the repo root is a flat view of every skill
(symlinks into the category folders) that both tools read natively:

```bash
# Inside a checkout of this repo, Codex (repo tier) and Gemini CLI
# (project tier) discover .agents/skills/ automatically.

# Install a skill for all projects:
gemini skills install https://github.com/CowDogMoo/squad-skills  # Gemini CLI
cp -r writing-quality/comment-scrub-playbook ~/.agents/skills/   # Codex, user scope
```

The repo is also a Codex plugin (`.codex-plugin/plugin.json`), pointing
at the same `.agents/skills/` view.

### Any other host

Skills live in a directory containing a single `SKILL.md`. Wire a host
to this repo by pointing it at the directory or referencing the file:

```bash
# From a squad agent — reference the skill from its task.md / prompts
# (the squad runner loads the SKILL.md body verbatim).

# From any host that supports a user-skills directory — drop the
# folder in place. Copy the skill directory itself; the category
# folder above it is repo organization only.
cp -r writing-quality/comment-scrub-playbook /path/to/host/skills/
```

## Available Skills

Skills are grouped into category folders. The category is repo
organization only — skill names, invocation, and behavior don't change
with the folder a skill lives in. Each category folder is registered in
`.claude-plugin/plugin.json`'s `skills` list; the plugin loader scans
each listed path exactly one level deep.

### engineering/

Language knowledge bases (review, testing, documentation, security), the
Ansible, Taskfile, Cobra/Viper, README, changelog and Grafana standards, the
shared review and audit loops, and pipelines that chain
[squad-agents](https://github.com/cowdogmoo/squad-agents) agents. Those
agents load these by name, so they ship in the main `squad-skills` plugin.
squad also reads only that manifest's `skills` list when it scans this repo
as a catalog.

| Skill | Description |
| --- | --- |
| [ansible-molecule-guide](./engineering/ansible-molecule-guide) | Molecule testing for Ansible roles: scenario layout, converge and verify playbooks, multi-platform matrices, idempotence. |
| [ansible-standards](./engineering/ansible-standards) | How to write and review Ansible: naming, FQCN, variables, handlers, error handling, idempotency, security, linting. |
| [changelog-standards](./engineering/changelog-standards) | Keep a Changelog entries, semantic versioning, and antsibull-changelog fragments for Ansible collections. |
| [cobra-viper-best-practices](./engineering/cobra-viper-best-practices) | Cobra and Viper for Go CLIs: command design, flags, config binding, errors, completions, anti-patterns. |
| [go-documentation-standards](./engineering/go-documentation-standards) | Go doc comments per the spec: syntax by declaration type, what to document, common mistakes. |
| [go-pipeline](./engineering/go-pipeline) | Runs go-cobra, go-review, go-tests, then go-doc-comments over a module, with build and test gates between stages. |
| [go-review-criteria](./engineering/go-review-criteria) | What to look for reviewing Go: errors, concurrency, interfaces, API design, performance, package layout. |
| [go-security-audit](./engineering/go-security-audit) | Runs the go-security-injection and go-security-resources subagents in parallel, then checks build and tests. |
| [go-testing-patterns](./engineering/go-testing-patterns) | Idiomatic Go tests: table-driven, subtests, helpers, mocking, benchmarks, coverage, and what not to test. |
| [golang-security-guide](./engineering/golang-security-guide) | Go security: static-analysis tools, common vulnerabilities, memory safety, gRPC, cryptography. |
| [grafana-dashboard-standards](./engineering/grafana-dashboard-standards) | Dashboard design: USE, RED and the Four Golden Signals, panel choice, sprawl, query performance. |
| [nodejs-documentation-standards](./engineering/nodejs-documentation-standards) | JSDoc for Node.js and TypeScript: syntax by declaration type, tags, what to document. |
| [nodejs-review-criteria](./engineering/nodejs-review-criteria) | What to look for reviewing Node.js and TypeScript: errors, async, types, API design, performance. |
| [nodejs-security-guide](./engineering/nodejs-security-guide) | Node.js and TypeScript security: static-analysis tools, common vulnerabilities, crypto, dependencies, ReDoS. |
| [nodejs-testing-patterns](./engineering/nodejs-testing-patterns) | Jest and Vitest patterns: parameterized tests, fixtures, mocking, async tests, coverage. |
| [python-documentation-standards](./engineering/python-documentation-standards) | Python docs: PEP 257 docstrings, comments, type hints, codetags, linter directives. |
| [python-review-criteria](./engineering/python-review-criteria) | What to look for reviewing Python: exceptions, type annotations, data models, function and class design, async. |
| [python-security-guide](./engineering/python-security-guide) | Python security: static-analysis tools, deserialization, web frameworks, crypto, supply chain, secrets. |
| [python-testing-patterns](./engineering/python-testing-patterns) | pytest patterns: parametrized tests, fixtures, mocking, async, Hypothesis, snapshots, coverage. |
| [readme-standards](./engineering/readme-standards) | What belongs in a README: essential sections, progressive disclosure, writing style, project-type variations. |
| [review-loop](./engineering/review-loop) | The loop the go-review, rust-review, python-review and nodejs-review agents share: discovery, edit or readonly mode, verify after edit, budget, severity scale, report formats. The caller supplies language, globs, and verify commands. |
| [rust-documentation-standards](./engineering/rust-documentation-standards) | Rustdoc: comment syntax by item type, special sections, intra-doc links, doc tests. |
| [rust-pipeline](./engineering/rust-pipeline) | Runs rust-review, rust-tests, then rust-doc-comments over a crate or workspace, with clippy, test, and build gates. |
| [rust-review-criteria](./engineering/rust-review-criteria) | What to look for reviewing Rust: errors, ownership, concurrency, traits, API design, performance, security. |
| [rust-testing-patterns](./engineering/rust-testing-patterns) | Rust tests: unit and integration, rstest and test-case, async, mocking, property tests, doc tests. |
| [security-audit-loop](./engineering/security-audit-loop) | The loop the six security stage agents (Go, Node.js, Python; injection and resources) share: discovery, edit or readonly mode, verify and revert, severity scale, report formats. The caller supplies language, globs, and commands. |
| [taskfile-standards](./engineering/taskfile-standards) | go-task Taskfile standards: structure, variables, task design, dependencies, cross-platform use, CI, security. |

### testing/

| Skill | Description |
| --- | --- |
| [enqueue-coverage-targets](./testing/enqueue-coverage-targets) | Raises coverage in Go, Node.js, Python, or Rust. `scripts/enqueue.sh` measures once and queues every unit below target. You drain the queue writing tests, then re-measure. |
| [quorum](./testing/quorum) | A completion gate. Deterministic checks and one skeptic seat go over your acceptance criteria, and a judge script decides. Any veto, abstention, or missing ballot means NOT_COMPLETE. |
| [score-coverage-and-report-gaps](./testing/score-coverage-and-report-gaps) | Measure baseline coverage, list untested functions and packages, write tests for the biggest gaps, then report the before and after. |
| [test-writer-honesty](./testing/test-writer-honesty) | Rules for any test-writing run: don't clobber existing tests, don't fall back to `Write` when `Edit` fails, tie the report to `git diff --stat`. |

### writing-quality/

| Skill | Description |
| --- | --- |
| [comment-scrub-playbook](./writing-quality/comment-scrub-playbook) | Sorts source comments into five delete-candidate categories and decides delete, trim, or keep. The caller supplies the language and build-verify command. |
| [detect-llm-tells](./writing-quality/detect-llm-tells) | Scores prose or code comments against eight LLM-tell categories. Three or more converging categories gets flagged. |
| [doc-comments-discovery-and-fix-loop](./writing-quality/doc-comments-discovery-and-fix-loop) | Finds public declarations with missing or weak doc comments, fixes the worst first, checks it still compiles, and reports. |

### music/

| Skill | Description |
| --- | --- |
| [ableton-double-track-timing](./music/ableton-double-track-timing) | Finds timing slips between doubled guitar tracks from the saved `.als`. Runs a clip-placement check, a section compare, and a DI attack-envelope check, each with an injected-shift control. Fixes only when asked, dry run first. |
| [ableton-live-computer-use](./music/ableton-live-computer-use) | Drives Ableton Live 12 by screen control for what `ableton-mcp` can't do: Settings, Collect All, bounce, consolidate, plug-in GUI edits, and dialogs; supported exports, saves, freeze, and warp-marker edits use server tools first. Bundles `live_manual.py` (searches the Live 12 manual) and `als_diff.py` (diffs two sets). |
| [guitar-pro](./music/guitar-pro) | Reads, writes, and analyzes Guitar Pro tabs (`.gp5`, `.gp`, MusicXML) with a bundled PyGuitarPro/alphaTab helper that works around silent-corruption bugs in both. |
| [quad-cortex-neural-capture](./music/quad-cortex-neural-capture) | Quad Cortex Neural Capture on the author's rig: capture an amp-sim plugin, edit the hosting preset in Cortex Control, and measure the result against the plugin with `analyze.py` (null test, band deltas, coherence, ESR). Also covers the Odeholm thall amp. |
| [quad-cortex-preset-to-plugin](./music/quad-cortex-preset-to-plugin) | The reverse: rebuild a Quad Cortex preset as a Neural DSP plugin chain, re-amp the DI offline with `render_chain.py`, and score it against the QC. |
| [tab-vs-recording](./music/tab-vs-recording) | Scores how faithful a MIDI guitar tab is to a recording with `compare_tab.py`: same-song confidence, note-level F-measure, and per-quarter scores that point at the wrong passages. |
| [transcribe-guitar-riff](./music/transcribe-guitar-riff) | Works out the notes of a recorded riff from an Ableton clip or a WAV, settles the octave, and delivers cleaned MIDI, an A/B reference track in Live, and a verified `.gp5` tab. |

### release/

| Skill | Description |
| --- | --- |
| [ansible-collection-release](./release/ansible-collection-release) | Cuts an Ansible collection release: picks the SemVer bump, writes and checks the changelog fragment, runs the Taskfile release flow, and verifies the GitHub release and Galaxy publish. |

### cooking/

| Skill | Description |
| --- | --- |
| [detect-dinner-freezer-protein](./cooking/detect-dinner-freezer-protein) | Maps a dish name (and optionally a recipe URL) to the protein to thaw that morning, like `chicken` or `meatballs`, or `null` with a reason for meatless dishes. |
| [extract-recipe-grocery-list](./cooking/extract-recipe-grocery-list) | Pulls ingredients from recipe URLs (schema.org JSON-LD first) into one deduplicated grocery list grouped by aisle, with the dish each item is for. |

### devices/

| Skill | Description |
| --- | --- |
| [organize-iphone-home-screen](./devices/organize-iphone-home-screen) | Reorganizes an iPhone Home Screen from a Mac over USB with the Unjiggle CLI. Scan, plan with you, preview, apply after approval, rescan. `installed_first.py` puts installed apps ahead of offloaded ones in folders. |

## Skill Structure

Layout follows Anthropic's
[Complete Guide to Building Skills for Claude](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf),
with each skill nested one level down in a category folder:

```text
category-name/skill-name/
├── SKILL.md       # required — main skill file
├── scripts/       # optional — executable code (Python, Bash, etc.)
├── references/    # optional — supporting docs loaded on demand
├── assets/        # optional — templates, fixtures, fonts, icons
└── evals/
    ├── evals.json # required — test prompts + expectations
    └── files/     # optional — input fixtures the prompts refer to
```

Only `SKILL.md` and `evals/evals.json` are required. A skill is
self-contained: everything it runs lives under its own directory, so it
can be copied to another host as one folder. When two skills would
share a script, they are usually one skill with per-variant
`references/` and `scripts/` (see `enqueue-coverage-targets`), not two
skills reaching into a shared directory. Put a `references/<topic>.md` next to
`SKILL.md` and link to it from the body when you have a lookup table or
catalog that doesn't need to be in context every run — see
[`detect-llm-tells/references/`](./writing-quality/detect-llm-tells/references)
for an example.

**No `README.md` inside a skill folder.** The repo-level README is for
human visitors; all skill-facing documentation belongs in `SKILL.md` or
`references/`.

`SKILL.md` is markdown with YAML frontmatter:

```markdown
---
name: skill-name
description: One sentence covering both WHAT the skill does and WHEN to use it. Mention the file types or trigger phrases a user is likely to say.
---

# Body

Objective, inputs, step-by-step instructions, host-portability notes,
and guardrails ("never check out", "stop if you see a sign-in page").
```

### Frontmatter rules

| Field           | Required | Notes                                                                                                                                                                |
| --------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`          | yes      | kebab-case; must match the directory name exactly. No spaces, capitals, or underscores. Must not contain `claude` or `anthropic` (reserved).                         |
| `description`   | yes      | Single line, ≤1024 chars. Drives skill selection, so it **must** include both WHAT the skill does and WHEN to use it (trigger conditions). No `<` or `>` characters. |
| `license`       | no       | SPDX identifier if the skill is published (e.g. `MIT`, `Apache-2.0`).                                                                                                |
| `compatibility` | no       | 1–500 chars. Environment requirements (target host, system packages, network access).                                                                                |
| `metadata`      | no       | Free-form map. Common keys: `author`, `version`, `mcp-server`.                                                                                                       |
| `allowed-tools` | banned   | Do not set it on a shared skill. squad intersects it across every loaded skill and never pops it, and Claude Code treats it as pre-approval, so it strips tools or weakens safety. CI fails on it. |

### Description heuristics

A description routes the skill, so it needs to read like a routing hint,
not a tagline:

- ✅ `Classify source-code comments into five delete-candidate categories and decide delete vs. trim vs. keep. Use when scrubbing useless or LLM-slop comments from a codebase.`
- ❌ `Helps with comments.` (no WHAT, no WHEN)
- ❌ `Implements the Comment entity model with hierarchical relationships.` (too technical, no user-facing trigger)

Include phrases users would actually say ("scrubbing comments", "doc
comments", "weekly shopping list") and mention file types or commands
when they're a strong signal.

### Body conventions

- **Lead with a "Host-environment translation" section** if MCP tool
  names differ across hosts. Map the abstract action (read a doc as
  HTML, drive a browser, ask the user a go/no-go) to each host's
  actual tool name once at the top instead of forking the prose.
- **State objective and guardrails up front** — what's done, what's
  "stop and ask".
- **Treat the body as a runbook**, not a manual. Numbered, executable
  steps — not narrative.
- **One H1, then `##` sections.** Keep `SKILL.md` under ~500 lines;
  when a section grows past what every run needs, move it to
  `references/<topic>.md` and leave a pointer saying when to read it.
- **Explain the why instead of shouting.** An all-caps MUST tells the
  model what to do on the one case you imagined; a sentence of
  rationale lets it handle the case you didn't. Reserve hard rules for
  things that have actually destroyed work, and say what happened.
- **Bundle repeated work as a script.** If every run would write the
  same shell or Python, put it in `scripts/` once and have the body
  call it. Scripts should run on any host with the language runtime
  and report failures instead of guessing.

## Host Portability

Skills here target multiple hosts and the MCP tool surface differs
across them. The pattern that works:

1. Write the skill against an abstract action ("read the doc as HTML",
   "navigate the browser", "ask the user a go/no-go question").
2. Provide a translation table at the top mapping the abstract action
   to each host's actual tool name.
3. Prefer the richer fallback path when the host exposes it (e.g. a
   Drive MCP that returns HTML preserves strikethrough formatting that
   a markdown export would drop).

## Creating a Skill

```bash
# 1. Create the directory inside the category folder that fits
#    (cooking/, devices/, engineering/, music/, release/, testing/,
#    writing-quality/). A new category also needs an entry in
#    .claude-plugin/plugin.json's "skills" list (or its own plugin in
#    .claude-plugin/marketplace.json, as music/ has), or the plugin
#    loader will never see it.
mkdir testing/my-skill

# 2. Write SKILL.md
cat > testing/my-skill/SKILL.md <<'EOF'
---
name: my-skill
description: One sentence describing exactly when to use this.
---

# Objective

# Inputs

# Step-by-step

EOF

# 3. Add evals — 2–3 realistic prompts with checkable expectations
mkdir -p testing/my-skill/evals
cat > testing/my-skill/evals/evals.json <<'EOF'
{
  "skill_name": "my-skill",
  "evals": [
    {
      "id": 1,
      "prompt": "What a real user would type, with concrete details.",
      "expected_output": "One sentence describing a correct result.",
      "files": [],
      "expectations": ["An objectively checkable statement", "Another one"]
    }
  ]
}
EOF
# An expectation is graded on the agent's final reply. To grade one on the
# tool calls and their output as well, write it as
# {"text": "...", "focus": "trace"}.

# 4. Validate before committing
pre-commit run --all-files
```

A skill is ready when:

- `name` matches the directory.
- `description` covers WHAT and WHEN, and would let the host pick it
  correctly from a list of 30 unrelated skills.
- The body is followable cold — no relying on conversation history.
- Guardrails are explicit ("never X", "stop if Y").
- `SKILL.md` stays under ~500 lines; bulky lookup tables live in
  `references/`.
- No `README.md` lives inside the skill folder.
- `evals/evals.json` exists with at least two evals, and the skill
  beats the no-skill baseline on them.

## Testing a Skill

Testing follows Anthropic's skill-creator loop: run each eval prompt
with the skill loaded and without it, compare, read the actual outputs
(not just pass/fail), then revise the skill and rerun.

```text
evals/evals.json          # prompts + expectations (checked in)
../my-skill-workspace/    # run outputs, grading, benchmark (gitignored)
    iteration-1/
        <eval-name>/with_skill/outputs/
        <eval-name>/without_skill/outputs/
```

Run it from Claude Code or Cowork with the `skill-creator` skill:
"run the evals for `my-skill`". It spawns the with/without runs,
grades each expectation, aggregates a benchmark, and opens a viewer.
Two habits keep the loop honest:

- **Look at the outputs before editing the skill.** Aggregate pass
  rates hide the interesting failures.
- **Generalize from the feedback.** The evals are a handful of
  examples; the skill will run on thousands. Fix the pattern, not the
  example.

Expectations should assert outcomes, not wording or tool choice, so a
valid answer phrased differently still passes. Fixtures the prompts
refer to live in `evals/files/` and are relative to the skill root.
Skills that depend on live hardware or the network (Quad Cortex,
recipe fetching) keep their evals but expect the runner to have that
access; pull request CI only validates the file's structure.

### Evals in CI

The `Skill Evals` workflow runs the evals of the skills allowlisted in
`.github/skill-evals.json` with `claude plugin eval`, on `main` only:
it starts by hand (`gh workflow run skill-evals.yaml --ref main`, with
`-f skill=<name>` for one skill), never on pull request content, and
each run waits for the owner to approve the `skill-evals` environment,
which holds the Claude token. Skills that need live hardware, a desktop
app, or the network are listed under `ci_skipped` with the reason; an
allowlisted skill with only some such cases names them in its
`skip_cases` (`"case-1": "<reason>"`), and the judge summary lists them
as skipped. The header of `.github/workflows/skill-evals.yaml`
describes how the job keeps the token away from skill content.

`claude plugin eval` blocks the agent from reading any directory named
`evals/`, so the agent can't see its expectations. CI therefore
never stages `evals/`. It copies only the files each case lists into
`eval-inputs/` and repoints the prompt's `evals/...` paths there.
Pull request CI stages every allowlisted skill the same way and fails
when a case's inputs would be unreadable or a file the agent can reach
holds an expectation.

`-f ablation=true` adds a no-skill baseline arm to each skill case and
reports the score delta, which is the evidence that a skill earns its
tokens. A case with inputs grants them to both arms (`context.add_dirs`),
so the baseline sees the same files. The workflow also runs on a monthly
schedule with the skill and trigger suites and the baseline arm, one
run per case; it still waits for the owner's approval.

The `engineering/` knowledge skills are allowlisted in two halves,
`"suite": "knowledge-1"` and `"suite": "knowledge-2"`, which keeps them
out of `-f suite=all` and the schedule. Each half runs only when
dispatched, always with the baseline arm and one run per case so it fits
the job's timeout:
`gh workflow run skill-evals.yaml --ref main -f suite=knowledge-1` (then
`-f suite=knowledge-2`; add `-f skill=<name>` for one skill). The
orchestrators (go-pipeline, go-security-audit, rust-pipeline) are in
`ci_skipped`: they need the Agent tool and the squad-agents subagents.

### Trigger evals

Skills whose descriptions overlap can steal each other's requests. Each
overlapping family has a trigger suite in its category's
`_trigger-evals/<family>.json`: at least 20 requests, each naming the one
skill it should load (or `null` for none), plus siblings it must not
load (`not`). Every family skill needs one request that should load it,
and every suite needs at least five should-not-trigger requests.

```json
{
  "family": "go",
  "description": "Go knowledge and orchestration skills.",
  "skills": ["go-review-criteria", "golang-security-guide"],
  "queries": [
    {"id": 1, "query": "Audit api/hooks.go for SQL injection.", "expect": "golang-security-guide", "not": ["go-review-criteria"]},
    {"id": 2, "query": "What's a buffered channel?", "expect": null}
  ]
}
```

CI stages a suite as one plugin holding every skill in the repository,
so the model routes against the listing users see, and grades only the
Skill tool's inputs. The workspace is empty, so each request is prefixed
with a fixed note saying the repository isn't checked out and only the
Skill tool is allowed: the case measures which skill the description
wins, not whether the model would search first. Run them with
`gh workflow run skill-evals.yaml --ref main -f suite=triggers` (add
`-f skill=<family>` for one family). Trigger cases are judged against
`trigger_threshold` in `.github/skill-evals.json`.

## Contributing

```bash
pre-commit install        # one-time
pre-commit run --all-files
```

CI runs the same checks:

- Every top-level directory is a category folder registered in
  `.claude-plugin/plugin.json`'s `skills` list (or is the source of
  another marketplace plugin, as `music/` is), and every directory
  inside a category has a `SKILL.md`.
- Frontmatter has `name` and `description`, both non-empty.
- `name` matches the directory name.
- `evals/evals.json` exists, names the skill, has ≥2 evals with
  prompts and ≥2 expectations each, and every referenced fixture
  exists.
- Every trigger suite in `_trigger-evals/` validates: ≥20 requests, ≥5
  that should load no family skill, and one request per family skill.
- Markdown lints clean (`markdownlint`), YAML lints clean
  (`yamllint`), and frontmatter parses.
- `.github/scripts/check_skills.py policy`: no skill declares
  `allowed-tools` and all plugin manifests carry the same `version`. On
  pull requests, `check_skills.py version-bump` fails when skill or
  manifest files changed without a version bump.
- `claude plugin validate --strict` passes for the main plugin, the
  music plugin, and the marketplace.
- The bundled script suites pass: `music/guitar-pro/scripts/test_gp_tab.py`,
  `music/transcribe-guitar-riff/scripts/selftest.py`,
  `music/ableton-double-track-timing/evals/test_fixtures.py`,
  `testing/enqueue-coverage-targets/scripts/test_enqueue.py`, and
  `testing/quorum/scripts/test.mjs`. Pre-commit runs them through
  `.hooks/run-script-tests.sh` when their files change.

---

**Maintained by [Jayson Grace](https://github.com/CowDogMoo)** |
[Issues](https://github.com/cowdogmoo/squad-skills/issues) |
[squad-agents](https://github.com/cowdogmoo/squad-agents) |
[squad](https://github.com/cowdogmoo/squad)
