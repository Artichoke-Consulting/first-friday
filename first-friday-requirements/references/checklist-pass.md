# Checklist pass

Run this on one epic at a time. Report findings first, then apply fixes after approval.

## Check 1: Does each story reflect what the client told us?
Re-read each acceptance criterion against its cited sources. Typical failures:
- **Criteria with no source.** Plausible additions such as "recorded with user and date" or "a failed step can be retried". Move them to open questions.
- **Criteria copied from a template or example** rather than from the client.
- **Policy details misread.** For example, an exception *category* written as an automatic rule, or the wrong approver for one branch. Re-check written policy line by line.
- **Assumptions that set requirements on out-of-scope systems.**
- **Solution leaking into stories.** Hold it for solution design.
- **Low-value stories built on thin evidence.** Reframe around the actual pain, or drop.

## Check 2: Are connections across sources caught and merged?
- Two stories citing the same source with overlapping criteria usually mean a merge.
- Remove duplicate criteria and link the stories instead.
- Add "is blocked by" links where one story's criteria presume another exists.
- Check whether evidence in one epic also applies elsewhere.

## Check 3: Does the set tell a coherent story for the client and for prototyping?
- **Catch-all epics.** If more than about a third of an epic is internal operations, propose a split.
- **Reading order.** The main user flow should read start to finish.
- **Size.** Split any story that can't take a single T-shirt size.

## Check 4: Is the new-responsibility load visible and paced?
This is the change management check.
- Count the stories with Responsibility Frequency. A low count usually undercounts the change.
- Ask "who does this today?" for every manual step the sources mention. If unknown, it becomes an open question, not a tag.
- Look for **concentration**: many new tasks landing on one role. Raise it as a staffing question.
- Pacing needs phasing, so note it for the prioritization session.

## Output format
For each check, a table: row/Req ID, issue, proposed fix. Then "Decisions needed". Correct any error from earlier messages explicitly.
