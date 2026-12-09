# First Friday

Free tools for requirements and change management work.

## Kits

| Kit | What it does |
|---|---|
| [Requirements Kit](first-friday-requirements/) | A curated walkthrough from discovery notes to organized, traceable system requirements for Jira or any requirements repository |

## Requirements Kit

**A curated walkthrough from discovery notes to organized system requirements.**

The Requirements Kit is a free Claude skill. It takes what you gathered in discovery and guides you, one decision at a time, to a traceable set of system requirements: Epics, Features and Stories, ready for Jira or any requirements repository.

It isn't a one-click generator. Turning discovery into requirements depends on judgment calls: which sources to trust, which conflicts matter, and who owns new work. The kit does the reading, drafting, cross-referencing and record-keeping, and stops at each point where a person needs to decide.

### What goes in

- **Discovery material:** call transcripts, meeting notes, client policies and documents, sample reports, system exports
- **Optional:** your team's field mapping or story format, a role list, labels, out-of-scope systems
- **For later versions:** the files saved from the previous run

### How it runs

| Step | What happens | You decide |
|---|---|---|
| 1. Orient | Agree conventions, epics, roles and scope | The setup |
| 2. Take inventory of sources | Open every file, check it is what it claims to be, screen for sensitive data | Which sources to use |
| 3. Draft v1 | Draft from the core sources only | Whether the judgment calls stand |
| 4. Run the checklist | Check every story against its sources, merge duplicates, surface new work for staff | Which fixes to apply |
| 5. Settle structure | Fix catch-all epics and hidden operational work | How the work is organized |
| 6. Add sources | Review riskier sources one at a time | How each source is used |
| 7. Build the full version | Merge everything, log every conflict, keep IDs stable | How conflicts are handled |
| 8. Hand off | Package the results with open questions and next steps | When the next review happens |

### What comes out

- **A workbook** with requirements, open questions, conflicts, source coverage and a change log
- **An import file** (CSV) for Jira or any other repository
- **Saved files** that keep every requirement's ID the same from one version to the next

Every acceptance criterion traces to something a stakeholder said or wrote. Anything else is logged as an open question.

## Install in Claude

1. Go to [Releases](../../releases) and, under **Assets**, download `first-friday-requirements.zip`.
   **Don't** use "Source code (zip)" or the green Code button. Those contain the whole repository and are the wrong shape for Claude.
2. Make sure code execution and file creation is turned on (on work accounts, an admin may control this).
3. In Claude, go to Customize > Skills, click "+", then "+ Create skill", then "Upload a skill", and upload the ZIP.

Menus change; see [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

To try it, ask Claude: *"Use first-friday-requirements to build the workbook from the example data."* The example (a library room booking project) is entirely fictional.

## Before you use real data

- Check your organization's AI policy and your client contracts.
- Never upload passwords, keys, payment, bank or government ID numbers.
- Review everything. You are responsible for what you deliver.
