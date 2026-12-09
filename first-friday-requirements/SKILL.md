---
name: first-friday-requirements
description: Turn discovery material (call notes, transcripts, client documents) into a traceable, review-ready set of requirements as Epics, Features and Stories, built for Jira and portable to any requirements repository. Use whenever the user asks to create, re-run or version requirements, draft user stories or a requirements matrix from discovery calls or documents, prepare a Jira import, run a quality review on stories, decide which discovery sources to trust, or add new notes to an existing requirements set.
---

# Requirements from discovery

Build and evolve a requirements set from discovery material. Every story traces back to something a stakeholder said or wrote.

The method is deliberately slow at the start and fast at the end. Start narrow, review your own draft against the checklist, decide risky sources one at a time, then widen. Skipped steps tend to come back as rework.

## Inputs

| Input | Required? | Examples |
|---|---|---|
| Discovery material | Yes | Call transcripts, meeting notes, discovery docs, client policies, sample reports, system exports |
| Team conventions | No (defaults provided) | Field mapping, story format, role list, labels |
| Scope or deliverable context | No | What this feeds and when it's due; systems that are out of scope |
| Previous version | Only for re-runs | The last data file and `ids.json` |

## Outputs

| Output | What it holds |
|---|---|
| Workbook (`.xlsx`) | Read Me, Requirements (one row per Epic, Feature, Story), Open Questions, Conflicts (if any), Coverage, Sources, Change Log, optional restricted tab |
| Import file (`.csv`) | The requirement rows only, ready to map into Jira or another repository |
| `data.json` and `ids.json` | The editable source and the stable Req ID map. Keep both for the next run |

Jira is the assumed destination, but the result is just structured data. Any requirements repository that takes rows and columns works; adjust names and column mapping to match.

Tell the user the inputs and outputs in your first reply, and say which inputs are still missing.

## Working style (every phase)

- Say what the work feeds (a deliverable, a milestone, a sprint) and keep referring to it.
- One decision per message. When something needs the user's call, give the facts, why it matters, 2–3 options in a table, and a recommendation. Then stop and wait.
- Present findings as a table **before** changing the workbook. Apply changes only after approval.
- Correct your own earlier mistakes visibly (e.g., "Correction: I said row 12; it's row 15").
- Concise. Tables over prose. Cite specific locators (call and timestamp, file and sheet), never bare document names.

## Phase 0: Orient

1. Ask whether the team has a field mapping or story format document. If so, read it and confirm it's the current version; it overrides the defaults. If not, use `references/conventions.md`.
2. Settle the setup: epics, a fixed role list, labels, out-of-scope systems, and where the output is going.
3. List the conventions you will apply in one compact table: hierarchy, naming, story template, roles, citation format, labels, fields left blank.
4. Flag any conflict between the documents and what the user has told you. Ask which wins.
5. If the user skips a setup question, don't block. Say which default or assumption you're using, record it in Open Questions, and carry on.

## Phase 1: Source inventory (don't draft yet)

1. List every candidate source: what it is, how it will be cited, include or exclude.
2. **Open each file and check that its content matches its name.** Mislabeled calls and unreadable screenshots are common.
3. **Check for restricted data** (bank, card or ID numbers, passwords, keys). Ask the user whether the files have been screened and what their organization's AI policy and client contracts allow. If you come across restricted data, stop, say so plainly, and don't reproduce it.
4. Ask the user to confirm the source list. Do not start drafting until they do.

## Phase 2: v1, the narrow draft

Draft from the confirmed core sources only, usually the most structured ones.

- Follow the conventions. In particular:
  - Write outcomes, not solutions.
  - Don't invent processes the client hasn't defined; use `proposed-process` and open questions.
  - Write reports as reporting stories ("reproduce report X"), never as field lists.
  - Merge the same need across sources into one story and cite every one.
- Every acceptance criterion must trace to something the client said or wrote. If it doesn't, it belongs in "Assumptions and open questions". Record each criterion's sources in `ac_src` so the trace can be checked.
- Set Responsibility Frequency for tasks that will be new to the client's staff.
- Write the data as JSON matching `assets/data_template.json` (see `assets/example_data.json` for a filled example), then build:
  `python scripts/build_workbook.py data.json out.xlsx --ids ids.json --csv import.csv`
- The builder checks labels, links, roles, sources and per-criterion sources; looks for banned terms and possible restricted data in every field; and lists uncited coverage items. Fix every error before presenting. Never work around a restricted-data error by rewording the value: remove it.
- Present: counts, what's in each tab, and 3–6 judgment calls for the user to check.

## Phase 3: Checklist pass

Run the four checks in `references/checklist-pass.md` on one epic at a time, **before** a human reviewer sees it.

- Output: one findings table per check (row ID, issue, proposed fix), then "Decisions needed".
- Apply only after approval. Bump the minor version (v1 → v1.1) and add Change Log rows.

## Phase 4: Structure decisions

The checklist usually exposes structural problems: catch-all epics, internal operations hiding in a customer-facing epic, invisible transition work. Offer concrete options and let the user decide.

- If work is moving to client staff (from a vendor, volunteer, or legacy team), consider a transition epic. A story moves there when its outcome **is** the staff task. Otherwise it stays in its functional epic and carries Responsibility Frequency.
- Record structure decisions in the Open Questions tab.

## Phase 5: Widen sources, one decision at a time

Before using "all sources", walk the user through each risky source using `references/source-decisions.md`.

## Phase 6: vN, all sources

- Merge new sources into existing stories first; create new stories only where a full source supports them.
- **Conflict rule:** agree which source type wins (default: written client documents beat call notes, and later calls beat earlier ones). Log every disagreement on the Conflicts tab and in the story's open questions. Never resolve one silently.
- Resolve flags the new sources answer. Remove decision labels only where a recorded decision settles the question.
- Keep **Req IDs stable**: pass the previous `ids.json` with `--ids`. Retired IDs are never reused. The Change Log lists new IDs, which is what to import if the last version is already in Jira.
- Run the checklist pass on any new epic before calling the version final.

## Phase 7: Hand-off

End with:
- the workbook and the import file;
- a short summary table by epic;
- a to-do list (remove restricted tabs before sharing, confirm open questions with the client);
- a reminder that a person must review the requirements before they are relied on;
- an offer for the next review.
