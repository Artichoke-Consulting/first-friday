# Default conventions

A team's own field mapping or story format document overrides these. Note any difference to the user.

## Hierarchy and naming
| Level | Jira work type | Summary format |
|---|---|---|
| Epic | Epic | `Epic-<Area>` (e.g., Epic-Room Booking) |
| Feature | Epic (see note) | `Feature-<Name>` (e.g., Feature-Booking Request) |
| Story | Story | Short logical name, no prefix |

**Note on the Feature level.** Jira's built-in hierarchy does not nest an Epic under an Epic. This kit imports both as Epics, makes Stories children of their Feature, and keeps the Epic grouping in a column and in the `Epic-`/`Feature-` names. Teams with a custom level above Epic can map Epics to it instead.

The builder requires the `Epic-` and `Feature-` prefixes. Add epics only by user decision.

## Description template (Stories)
```
Story: As a <role>, I want <one outcome>, so that <business value>.

Acceptance criteria:
- 3–6 plain, testable statements (Given/When/Then only if truly complex)
  Each criterion's sources go in `ac_src` (one list per criterion; every cite must also be in the story's `src`). The builder shows them in brackets after the criterion.

Assumptions and open questions:
- Assumption: ...
- Open: ...
- Decision (<source>): ...
- Conflict: ... See Conflicts tab.
```
Epics and Features carry a one- or two-sentence overview.

## Roles
Agree a short fixed list per project (e.g., Customer, Administrator, Finance). A role outside the list is written as the nearest fixed role, and the gap goes in Open Questions. System or integration stories may use the role that benefits.

## Writing rules
- One outcome per story. If "I want" lists several things, split the story or move detail into acceptance criteria.
- Write outcomes, not implementation. Solution design comes later.
- Solve the pain point, not the symptom.
- Write reports as reporting stories ("produce report X"), never as field or migration stories.
- Don't invent future processes. Use `proposed-process` and open questions.
- Merge the same need across sources and cite every supporting one.
- Every acceptance criterion traces to the client. Your own inferences go to open questions.
- In client-shared text, don't name other clients, reuse their builds, or include individuals' names or figures that don't need to be there.

## Labels (default set; a project can replace it in `meta.labels`)
`audit-trail`, `vendor-dependent`, `exec-decision`, `proposed-process`, `prototype-validate`, `compliance`, `pain-point`, `wish-list`. Don't invent labels mid-draft.

## Responsibility Frequency
Daily, Weekly, Monthly, Quarterly, Annual, Per event, or TBD. Set it only when the story creates a task that is new to the client's staff. Use TBD when the client hasn't said how often. Leave it blank otherwise.

## Fields left blank when drafting
Fix Version (Phase), Priority, T-shirt Size, Solution Design, Approver, Approval Date, Resolution. Status is `New`. Flagged is `Impediment` plus a Flag Comment stating what is needed and from whom.

## Citations (Discovery Source)
| Source | Format |
|---|---|
| Numbered discovery document | `1.4` (call.item) |
| Call notes or transcript | `Call2 (00:22:28)` |
| Supporting-only source | `PS.N` (confirms stories, can't create them) |
| Client document | `CLIENT:<file name>` |
| Vendor export or document | `VENDOR:<file name>` |

Separate multiple sources with `; `. Never invent a source.

## Dependencies
Use "Is Blocked By" with row keys only. Core items are the things that block others. In the CSV, each blocking link is its own `Is Blocked By` column holding the blocker's `Work item ID`.

## Getting the output into Jira or another repository
- The `.csv` file lists Epics, then Features, then Stories, so parents exist before children.
- In Jira, use the CSV import under external system import (the bulk-create option can't map parent and child). Map `Work item ID` and `Parent`. Check the current Jira documentation, and test with a few rows in a sandbox project first.
- Create any custom fields before importing. Map the `Is Blocked By` columns to the "is blocked by" link type.
- **Later versions:** `#` and `Work item ID` are renumbered each build; `Req ID` is not. If an earlier version is already imported, don't import the whole file again. Import only the new Req IDs listed in the Change Log, and update changed rows in place, matched on Req ID. Check your tool's documentation for updating existing items.
- Other tools: map the columns to your fields. Nothing depends on Jira except the naming.
- Never share a restricted tab.
