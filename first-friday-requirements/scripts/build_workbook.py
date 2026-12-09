#!/usr/bin/env python3
"""Build a Jira-ready requirements workbook from a JSON data file.

Usage:
  python build_workbook.py data.json out.xlsx [--ids ids.json] [--csv import.csv]

--ids: stable Req ID map (key -> ID). Read if it exists; written back after the build.
       Existing keys keep their IDs; new keys get the next free number; retired IDs are never reused.

--csv: also write the requirement rows as a CSV for Jira or another repository (restricted tab never included).

Checks run on every build: labels, links, roles, sources, banned terms (in every text field and tab),
optional per-criterion sources ("ac_src"), and possible restricted data (passwords, keys, card or ID numbers)
anywhere in the file. Restricted-data errors name the field, never the value.

Requires openpyxl (pip install openpyxl).

See assets/data_template.json for the input format. Exits non-zero on validation errors.
"""
import csv, json, os, re, sys, argparse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DEFAULT_LABELS = ["audit-trail", "vendor-dependent", "exec-decision", "proposed-process",
                  "prototype-validate", "compliance", "pain-point", "wish-list"]
DEFAULT_PREFIXES = ["CLIENT:", "VENDOR:"]
DEFAULT_CONFLICT_RULE = "Written client documents win over call notes; later calls win over earlier ones."
FREQS = {"", "Daily", "Weekly", "Monthly", "Quarterly", "Annual", "Per event", "TBD"}
FONT = "Arial"
HDR = PatternFill("solid", start_color="1F3864")
EPF = PatternFill("solid", start_color="D9E1F2")
FTF = PatternFill("solid", start_color="EEF3E2")
RED = PatternFill("solid", start_color="F8CBAD")
thin = Side(style="thin", color="BFBFBF")
BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")


def cellw(ws, r, c, v, bold=False, fill=None):
    x = ws.cell(row=r, column=c, value=v)
    x.font = Font(name=FONT, size=10, bold=bold); x.alignment = WRAP; x.border = BRD
    if fill: x.fill = fill
    return x


RESTRICTED = [
    ("password or passcode", re.compile(r"\b(pass(word|code)|pwd)\s*(is|:|=)\s*[\"']?(?=[^\s.,;)]*[\d!@#$%^&*_+=?-])[^\s.,;)]{4,}", re.I)),
    ("key, secret or token", re.compile(r"\b(api[ _-]?key|secret|token)\s*(is|:|=)\s*[\"']?\S{8,}", re.I)),
    ("card or account number", re.compile(r"(?<![\d.])\d(?:[ -]?\d){12,18}(?![\d.])")),
    ("ID number", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
]


def walk(obj, path=""):
    """Yield (path, text) for every string in the data file."""
    if isinstance(obj, dict):
        for k, v in obj.items(): yield from walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj): yield from walk(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def header(ws, cols, widths, freeze="A2"):
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row=1, column=i, value=c)
        x.font = Font(name=FONT, bold=True, color="FFFFFF"); x.fill = HDR; x.border = BRD
        x.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = freeze


def write_csv(path, rows, num, rid, summ):
    """Epics, then Features, then Stories. Only Stories get a Parent (Jira can't nest Epic under Epic)."""
    order = {"Epic": 0, "Feature": 1, "Story": 2}
    by_key = {r["key"]: r for r in rows}
    nl = max([len(r["labels"]) for r in rows] + [1])  # one column per label value
    nb = max([len(r["blk"]) for r in rows] + [1])  # one column per blocking link
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Work item ID", "Parent", "Issue Type", "Summary", "Description"] + ["Labels"] * nl +
                   ["Req ID", "Epic Group", "Discovery Source", "System", "Responsibility Frequency",
                    "Flag Comment", "Status"] + ["Is Blocked By"] * nb)
        for r in sorted(rows, key=lambda x: order[x["level"]]):
            story = r["level"] == "Story"
            if r["level"] == "Epic":
                group = r["summary"]
            elif r["level"] == "Feature":
                group = summ[r["parent"]]
            else:
                group = summ[by_key[r["parent"]]["parent"]]
            blk = [num[k] for k in sorted(r["blk"], key=lambda k: num[k])]
            w.writerow([num[r["key"]], num[r["parent"]] if story else "", "Story" if story else "Epic",
                        r["summary"], r["desc"]] + r["labels"] + [""] * (nl - len(r["labels"])) +
                       [rid[r["key"]], group, "; ".join(r["src"]), r["system"], r["freq"], r["flag"], "New"] +
                       blk + [""] * (nb - len(blk)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data"); ap.add_argument("out"); ap.add_argument("--ids"); ap.add_argument("--csv")
    a = ap.parse_args()
    D = json.load(open(a.data, encoding="utf-8"))
    meta = D.get("meta", {})
    errors, warnings = [], []
    allowed = set(meta.get("labels") or DEFAULT_LABELS)
    prefixes = tuple(meta.get("source_prefixes") or DEFAULT_PREFIXES)

    epics, features, stories = D["epics"], D["features"], D["stories"]
    ekeys = {e["key"] for e in epics}; fkeys = {f["key"] for f in features}
    skeys = [s["key"] for s in stories]
    allkeys = ekeys | fkeys | set(skeys)
    if len(skeys) != len(set(skeys)): errors.append("Duplicate story keys")
    banned = [b.lower() for b in meta.get("banned_terms", [])]
    roles = meta.get("roles", [])

    for e in epics:
        if not e["summary"].startswith("Epic-"): errors.append(f"{e['key']}: epic summary must start with 'Epic-'")
    for f in features:
        if f["epic"] not in ekeys: errors.append(f"{f['key']}: unknown epic {f['epic']}")
        if not f["summary"].startswith("Feature-"): errors.append(f"{f['key']}: feature summary must start with 'Feature-'")
    for s in stories:
        k = s["key"]
        if s["feature"] not in fkeys: errors.append(f"{k}: unknown feature {s['feature']}")
        for l in s.get("labels", []):
            if l not in allowed: errors.append(f"{k}: label '{l}' not in agreed list")
        if s.get("freq", "") not in FREQS: errors.append(f"{k}: bad Responsibility Frequency '{s.get('freq')}'")
        for b in s.get("blocked_by", []):
            if b not in allkeys: errors.append(f"{k}: blocked_by unknown key {b}")
        if not s.get("src"): errors.append(f"{k}: no Discovery Source")
        n = len(s.get("ac", []))
        if n < 2 or n > 6: warnings.append(f"{k}: {n} acceptance criteria (aim for 3-6)")
        if roles and not any(s["story"].startswith(pre + r) for r in roles for pre in ("As a ", "As an ", "As ")):
            warnings.append(f"{k}: story role not in fixed list")
        if "ac_src" in s:
            acs = s["ac_src"]
            if len(acs) != n: errors.append(f"{k}: ac_src has {len(acs)} entries for {n} acceptance criteria")
            for i, lst in enumerate(acs, 1):
                if not lst: errors.append(f"{k}: acceptance criterion {i} has no source")
                for c in lst:
                    if c not in s.get("src", []): errors.append(f"{k}: acceptance criterion {i} cites '{c}', which is not in src")
    for path, text in walk(D):
        if path.startswith("meta.banned_terms"): continue
        low = text.lower()
        for b in banned:
            if b and b in low: errors.append(f"{path}: contains banned term '{b}'")
        for label, rx in RESTRICTED:
            if rx.search(text): errors.append(f"{path}: possible restricted data ({label}). Remove it; reword if this is a false alarm")
    for e in errors: print("ERROR:", e)
    for w in warnings: print("WARN:", w)
    if errors: sys.exit(1)

    # ---- stable IDs ----
    frozen = json.load(open(a.ids)) if a.ids and os.path.exists(a.ids) else {}
    prefix = {e["key"]: e["prefix"] for e in epics}
    rid, num, rows = {}, {}, []
    def next_id(p):
        used = [int(v.split("-")[1]) for v in list(frozen.values()) + list(rid.values())
                if v.startswith(p + "-") and v.split("-")[1].isdigit()]
        return f"{p}-{max(used + [0]) + 1:03d}"
    def next_feature_id(p):
        used = [int(v[len(p) + 2:]) for v in list(frozen.values()) + list(rid.values())
                if v.startswith(p + "-F") and v[len(p) + 2:].isdigit()]
        return f"{p}-F{max(used + [0]) + 1:02d}"
    n = 0
    for e in epics:
        n += 1; num[e["key"]] = n; rid[e["key"]] = "EPIC-" + e["prefix"]
        rows.append(dict(level="Epic", key=e["key"], summary=e["summary"], parent=None, desc=e.get("desc", ""),
                         src=[], system="", labels=[], freq="", blk=[], flag=e.get("flag", "")))
        for f in [f for f in features if f["epic"] == e["key"]]:
            n += 1; num[f["key"]] = n
            rid[f["key"]] = frozen[f["key"]] if f["key"] in frozen else next_feature_id(e["prefix"])
            rows.append(dict(level="Feature", key=f["key"], summary=f["summary"], parent=e["key"], desc=f.get("desc", ""),
                             src=[], system=", ".join(f.get("system", [])), labels=[], freq="", blk=[], flag=f.get("flag", "")))
            for s in [s for s in stories if s["feature"] == f["key"]]:
                n += 1; num[s["key"]] = n
                rid[s["key"]] = frozen[s["key"]] if s["key"] in frozen else next_id(e["prefix"])
                acs = s.get("ac_src")
                d = "Story: " + s["story"] + "\n\nAcceptance criteria:\n" + "\n".join(
                    "- " + x + (f" [{'; '.join(acs[i])}]" if acs else "") for i, x in enumerate(s.get("ac", [])))
                d += "\n\nAssumptions and open questions:\n" + ("\n".join("- " + x for x in s.get("ao", [])) or "- None identified.")
                rows.append(dict(level="Story", key=s["key"], summary=s["summary"], parent=f["key"], desc=d,
                                 src=s.get("src", []), system=", ".join(s.get("system", [])), labels=s.get("labels", []),
                                 freq=s.get("freq", ""), blk=s.get("blocked_by", []), flag=s.get("flag", "")))
    retired = sorted(v for k, v in frozen.items() if k not in rid)
    summ = {r["key"]: r["summary"] for r in rows}

    wb = Workbook()
    # ---- Requirements ----
    ws = wb.active; ws.title = "Requirements"
    cols = ["#", "Req ID", "Level", "Issue Type", "Summary", "Parent #", "Parent Summary", "Description", "Discovery Source",
            "System", "Labels", "Responsibility Frequency", "Is Blocked By (#)", "Is Blocked By (Summary)", "Flagged",
            "Flag Comment", "Status", "Fix Version (Phase)", "Priority", "T-shirt Size", "Solution Design", "Approver",
            "Approval Date", "Resolution"]
    header(ws, cols, [5, 9, 9, 10, 36, 8, 30, 80, 28, 22, 28, 13, 11, 34, 9, 38, 9, 12, 9, 9, 14, 12, 11, 11], "F2")
    for i, r in enumerate(rows, 2):
        b = sorted(r["blk"], key=lambda k: num[k])
        vals = [num[r["key"]], rid[r["key"]], r["level"], "Story" if r["level"] == "Story" else "Epic", r["summary"],
                num[r["parent"]] if r["parent"] else "", summ.get(r["parent"], ""), r["desc"], "; ".join(r["src"]),
                r["system"], " ".join(r["labels"]), r["freq"], ", ".join(str(num[x]) for x in b),
                "; ".join(summ[x] for x in b), "Impediment" if r["flag"] else "", r["flag"], "New", "", "", "", "", "", "", ""]
        fill = EPF if r["level"] == "Epic" else FTF if r["level"] == "Feature" else None
        for j, v in enumerate(vals, 1):
            cellw(ws, i, j, v, bold=(r["level"] != "Story" and j in (3, 5)), fill=fill)
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{len(rows) + 1}"

    def ids(keys): return ", ".join(rid.get(k, k) for k in keys)

    # ---- Open Questions ----
    oq = wb.create_sheet("Open Questions")
    header(oq, ["#", "Topic", "Question", "Affects (Req ID)", "Source"], [5, 26, 90, 30, 22])
    r = 2
    for q in D.get("open_questions", []):
        for j, v in enumerate([r - 1, q["topic"], q["question"], ids(q.get("affects", [])), q.get("source", "")], 1): cellw(oq, r, j, v)
        r += 1
    for row in rows:
        if row["flag"]:
            for j, v in enumerate([r - 1, "Awaiting client input (flagged)", row["flag"], rid[row["key"]], "; ".join(row["src"])], 1): cellw(oq, r, j, v)
            r += 1

    # ---- Conflicts ----
    if D.get("conflicts"):
        cf = wb.create_sheet("Conflicts")
        header(cf, ["#", "Topic", "Source A", "Says", "Source B", "Says", "Handling", "Affects (Req ID)"], [5, 22, 18, 34, 26, 38, 34, 16])
        for i, c in enumerate(D["conflicts"], 2):
            for j, v in enumerate([i - 1, c["topic"], c["source_a"], c["says_a"], c["source_b"], c["says_b"], c["handling"], ids(c.get("affects", []))], 1):
                cellw(cf, i, j, v)
        cellw(cf, len(D["conflicts"]) + 3, 2, "Rule: " + meta.get("conflict_rule", DEFAULT_CONFLICT_RULE) + " Every conflict is logged, not silently resolved.")

    # ---- Coverage ----
    cites = {}
    for row in rows:
        for c in row["src"]:
            cites.setdefault(c, []).append(rid[row["key"]])
            cites.setdefault(c.split(" (")[0], []).append(rid[row["key"]]) if c.startswith(prefixes) else None
    cv = wb.create_sheet("Coverage")
    header(cv, ["Source", "Item", "Topic", "Cited by (Req ID)", "Note"], [30, 14, 46, 30, 56])
    rr, uncited = 2, []
    for src in D.get("coverage", []):
        for it in src["items"]:
            key = it.get("cite", it["item"])
            by = ", ".join(sorted(set(cites.get(key, []))))
            note = it.get("note", "") or ("" if by else "NOT CITED: review")
            if note.startswith("NOT CITED"): uncited.append(f"{src['source']} {it['item']}")
            for j, v in enumerate([src["source"], it["item"], it.get("topic", ""), by, note], 1):
                x = cellw(cv, rr, j, v)
                if note.startswith("NOT CITED"): x.fill = RED
            rr += 1
    for c in sorted(k for k in cites if k.startswith(prefixes) and " (" not in k):
        for j, v in enumerate([c.split(":")[0] + " file", "", c, ", ".join(sorted(set(cites[c]))), ""], 1): cellw(cv, rr, j, v)
        rr += 1

    # ---- Sources ----
    so = wb.create_sheet("Sources")
    header(so, ["Source", "Type", "Cite as", "How used"], [56, 22, 34, 60])
    for i, s in enumerate(D.get("sources", []), 2):
        for j, v in enumerate([s["name"], s.get("type", ""), s.get("cite", ""), s.get("use", "")], 1): cellw(so, i, j, v)

    # ---- Change Log ----
    cl = wb.create_sheet("Change Log")
    header(cl, ["#", "Area", "Change"], [5, 18, 120])
    added = sorted(v for k, v in rid.items() if k not in frozen) if frozen else []
    changes = D.get("changes", []) + ([{"area": "IDs", "change": "Retired IDs (not reused): " + ", ".join(retired)}] if retired else []) \
        + ([{"area": "IDs", "change": "New IDs this version: " + ", ".join(added)}] if added else [])
    for i, c in enumerate(changes, 2):
        for j, v in enumerate([i - 1, c["area"], c["change"]], 1): cellw(cl, i, j, v)

    # ---- Restricted tab (optional) ----
    rt = D.get("restricted_tab")
    if rt:
        sg = wb.create_sheet(rt.get("title", "INTERNAL - Restricted"))
        ncol = len(rt["columns"])
        sg.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
        b = sg.cell(row=1, column=1, value=rt["banner"])
        b.font = Font(name=FONT, size=11, bold=True, color="FFFFFF"); b.fill = PatternFill("solid", start_color="C00000"); b.alignment = WRAP
        sg.row_dimensions[1].height = 34
        for j, h in enumerate(rt["columns"], 1):
            x = sg.cell(row=2, column=j, value=h); x.font = Font(name=FONT, bold=True, color="FFFFFF"); x.fill = HDR; x.border = BRD
            sg.column_dimensions[get_column_letter(j)].width = rt.get("widths", [30] * ncol)[j - 1]
        for i, rowv in enumerate(rt["rows"], 3):
            rowv = [re.sub(r"\{(\S+?)\}", lambda m: rid.get(m.group(1), m.group(1)), str(v)) for v in rowv]
            for j, v in enumerate(rowv, 1):
                x = cellw(sg, i, j, v)
                if j == ncol and str(v).startswith("GAP"): x.fill = RED
        sg.freeze_panes = "A3"

    # ---- Read Me ----
    rm = wb.create_sheet("Read Me", 0)
    rm.column_dimensions["A"].width = 26; rm.column_dimensions["B"].width = 100
    cnt = {l: sum(1 for x in rows if x["level"] == l) for l in ("Epic", "Feature", "Story")}
    lines = [(meta.get("title", "Requirements") + " — Jira draft", "")] + [tuple(x) for x in meta.get("readme", [])] + [
        ("Req ID", "Stable ID per row. Use it in review comments; '#' may change between versions. Retired IDs are not reused."),
        ("Import", "Built for Jira; any requirements repository works. Epics and Features import as 'Epic', Stories as 'Story'. Use the CSV file for import. Remove any INTERNAL tab before sharing."),
        ("Re-import", "'#' and Work item ID are renumbered each version. If an earlier version is already imported, match rows on Req ID: import only new IDs (listed in the Change Log) and update changed rows in place."),
        ("Left blank on purpose", "Fix Version (Phase), Priority, T-shirt Size, Solution Design, Approver, Approval Date, Resolution."),
        ("Counts", f"{cnt['Epic']} Epics, {cnt['Feature']} Features, {cnt['Story']} Stories; {sum(1 for x in rows if x['flag'])} flagged.")]
    for i, (k, v) in enumerate(lines, 1):
        ca = rm.cell(row=i, column=1, value=k); cb = rm.cell(row=i, column=2, value=v)
        ca.font = Font(name=FONT, size=12 if i == 1 else 10, bold=True); cb.font = Font(name=FONT, size=10); cb.alignment = WRAP

    wb.save(a.out)
    if a.csv:
        write_csv(a.csv, rows, num, rid, summ)
    if a.ids:
        merged = dict(frozen); merged.update(rid); json.dump(merged, open(a.ids, "w"), indent=1)
    print(f"Built {a.out}: {cnt}; flagged {sum(1 for x in rows if x['flag'])}; retired {retired or 'none'}")
    if uncited: print("UNCITED coverage items:", ", ".join(uncited))


if __name__ == "__main__":
    main()
