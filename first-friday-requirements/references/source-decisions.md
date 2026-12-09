# Deciding sources

Take one source per message:

**Concern N of M: <source>**
- **Facts**: what the file actually is. Open it; don't trust the file name.
- **Why it matters**: risk to accuracy, confidentiality, scope or voice.
- **Options**: a table, A / B / C.
- **Recommendation**: one line.

Record each decision in the Sources tab and repeat it back in one line before the next.

## Screening checklist (every file)
- [ ] Content matches the file name and claimed date.
- [ ] Restricted data (bank, card or ID numbers, credentials). If found, stop and tell the user. Don't reproduce it.
- [ ] Restricted-use notices (audit or assurance reports, legal letters): who may read it?
- [ ] Whose voice is it: the client's, a vendor's, or your own team's notes?
- [ ] Does it describe an out-of-scope system?
- [ ] Is it a draft that changes often?
- [ ] Do the client contract and your AI policy allow it?

## Typical decisions (starting points, not rules)
| Source type | Typical decision | Reason |
|---|---|---|
| Restricted-use report | Internal gap check on a restricted tab only, and only if its terms allow; never cited in the repository | Limited audience |
| Pre-sales call | Supporting only (`PS.N`) | Early statements may be outdated |
| Vendor sales material | Exclude | Vendor's voice; pre-empts selection |
| Contract or statement of work | Exclude | Defines scope, not requirements |
| Client policies and documents | Full source (`CLIENT:`) | Written record |
| Vendor exports | Structure only (`VENDOR:`) | Avoids field-level stories |
| Out-of-scope system | No references; keep the need, reworded | Not part of this build |
| Specialist call (e.g., finance) | Full source; ask whether it needs its own epic | Easier review by that team |
| Draft deliverables | Usually ignore | Change often |
