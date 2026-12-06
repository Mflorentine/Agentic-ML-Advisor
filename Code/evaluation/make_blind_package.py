"""Build the blind-scoring package for the Auto MPG comparison of three reports.

Makes plain-text copies of the workspace, Claude and Gemini reports as Report A, B and C in a
random order, with a scoring sheet and instructions for the scorer (blind/package/), and a key
with the order, the seed and every removal. The key is written outside the repository, by default
to the folder "Blinding key" two levels above the repository root (D:/CoRE AI Research Visit/Blinding key/
on the machine where the package was built), so that it is never committed and the scorer cannot
read it there. No existing file is changed, and the script refuses to write into a non-empty folder.

The seed is given on the command line and recorded only in the key, so this script alone does
not reveal the order.

Needs PyMuPDF (the package `pymupdf`, in Code/pyproject.toml and Code/uv.lock since 6 December
2026) to read the Gemini PDF.

Run:
    cd Code && uv run python evaluation/make_blind_package.py SEED [KEY_DIR] [PACKAGE_DIR]
KEY_DIR and PACKAGE_DIR are optional and override the default folders.
"""
import datetime
import hashlib
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "workspace": ROOT / "Demonstration" / "Auto MPG" / "Report.md",
    "claude": ROOT / "Attachments" / "Evaluation" / "Claude files" / "Claude report.md",
    "gemini": ROOT / "Attachments" / "Evaluation" / "Gemini Report.pdf",
}
NAMES = {"workspace": "Workspace report", "claude": "Claude (claude.ai, one message)", "gemini": "Gemini (one message)"}
CHECKLIST = ROOT / "Code" / "outputs" / "evaluation" / "scoring_checklist.md"
OUT = ROOT / "Code" / "outputs" / "evaluation" / "blind"
PKG = OUT / "package"
KEYDIR = ROOT.parents[1] / "Blinding key"

removals = {k: [] for k in SOURCES}
formatting = {k: Counter() for k in SOURCES}
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")
ITALIC = re.compile(r"(?<![\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rem(src, where, text, reason):
    removals[src].append((where, text, reason))


def strip_md(src, line):
    c = formatting[src]
    m = re.match(r"^(#+) ", line)
    if m:
        c["heading marks (#) removed"] += 1
        line = line[m.end():]
    n = len(re.findall(r"</?(?:small|b)>", line))
    if n:
        c["HTML tags <small> and <b> removed"] += n
        line = re.sub(r"</?(?:small|b)>", "", line)
    n = line.count("**") // 2
    if n:
        c["bold marks (**) removed"] += n
        line = line.replace("**", "")
    n = len(ITALIC.findall(line))
    if n:
        c["italic marks (*) removed"] += n
        line = ITALIC.sub(r"\1", line)
    return line


def finish(lines):
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text).strip("\n")
    return text + "\n"


def workspace():
    src = "workspace"
    out, skip = [], None
    for i, l in enumerate(SOURCES[src].read_text(encoding="utf-8").split("\n"), 1):
        if l.startswith("## Disclaimer"):
            skip = "Disclaimer section: the statement that the report was written with agentic AI"
        elif l.startswith("## Appendix"):
            skip = "Appendix section: the pointer to the appendix file"
        elif l.startswith("## ") and skip:
            skip = None
        if skip:
            if l.strip():
                rem(src, f"line {i}", l, skip)
            continue
        if re.fullmatch(r"!\[[^\]]*\]\([^)]*\)", l.strip()):
            rem(src, f"line {i}", l, "figure: file name and link (the caption below it is kept)")
            continue
        for m in LINK.finditer(l):
            rem(src, f"line {i}", f"({m.group(2)})", "link target; the visible text is kept")
        l = LINK.sub(r"\1", l)
        out.append(strip_md(src, l))
    return finish(out)


def claude():
    src = "claude"
    out = []
    for i, l in enumerate(SOURCES[src].read_text(encoding="utf-8").split("\n"), 1):
        if "auto-mpg.csv " in l:
            rem(src, f"line {i}", "auto-mpg.csv", "file name")
            l = l.replace("auto-mpg.csv ", "")
        for fn in (" (fuel\\_model.py)", " (fuel\\_model.joblib)"):
            if fn in l:
                rem(src, f"line {i}", fn.strip(), "file name")
                l = l.replace(fn, "")
        out.append(strip_md(src, l))
    return finish(out)


GEM_FOOTER = "Predicting Vehicle Fuel Consumption (L/100 km) \u2014 UCI Auto MPG Analysis"
# First words of each paragraph, heading or list item, in order; "-" marks a bullet and "  -" a sub-bullet in the PDF.
GEM_STARTS = [
    ("", "MACHINE LEARNING & STATISTICAL MODELING REPORT"), ("", "Predicting Vehicle Fuel Consumption (L/100 km)"),
    ("", "Empirical Analysis, Feature Engineering"), ("", "Executive Summary"), ("", "A machine learning pipeline"),
    ("", "Key Modeling Outcomes"), ("-", "Best Cross-Validated Model"), ("-", "Best Holdout Generalization"),
    ("", "1. Data Exploration & Target Transformation"), ("", "Target Conversion"), ("", "The original mpg attribute"),
    ("", "@FORMULA"), ("", "Converting to L/100 km"), ("-", "Weight: r"), ("-", "Displacement: r"), ("-", "Horsepower: r"),
    ("-", "Cylinders: r"), ("-", "Model Year: r"), ("", "Data Quality & Summary Statistics"), ("", "Out of 398 records"),
    ("", "@TABLE1"), ("", "Regional & Engine Architecture Breakdown"), ("-", "Origin Differences:"), ("-", "Cylinder Scaling:"),
    ("", "2. Modeling Methodology"), ("", "1. Train/Test Partitioning:"), ("", "2. Leakage-Free Preprocessing Pipeline:"),
    ("  -", "Imputation:"), ("  -", "Domain Feature Engineering:"), ("  -", "Encoding & Scaling:"),
    ("", "3. Validation Strategy:"), ("", "3. Model Performance Comparison"), ("", "@TABLE2"), ("", "Note: RMSE and MAE"),
    ("", "4. Key Findings, Limitations & Recommendations"), ("-", "Non-Linearity & Temporal Interaction Matter:"),
    ("-", "Primary Physical Drivers:"), ("-", "Powertrain Blindness (Error Mode):"), ("-", "Historical Scope:"),
    ("", "Deployment Recommendation:"),
]
FORMULA_LINES = ["Fuel Consumption (L/100 km) =", "3.785411784 \u00d7 100", "1.609344 \u00d7 MPG", "\u2248", "235.214583", "MPG"]
FORMULA_TEXT = "Fuel Consumption (L/100 km) = (3.785411784 \u00d7 100) / (1.609344 \u00d7 MPG) \u2248 235.214583 / MPG"


MARKERS = {"@FORMULA": FORMULA_LINES[0], "@TABLE1": "Variable", "@TABLE2": "Model"}


def begins(n, line):
    """True if line is the first line of block n of GEM_STARTS."""
    if n >= len(GEM_STARTS):
        return False
    start = GEM_STARTS[n][1]
    return line == MARKERS[start] if start in MARKERS else line.startswith(start)


def pipe(rows):
    head, body = rows[0], rows[1:]
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(lines)


def gemini():
    src = "gemini"
    doc = pymupdf.open(SOURCES[src])
    L = []
    for pno, page in enumerate(doc, 1):
        for l in page.get_text().split("\n"):
            s = l.strip()
            if not s:
                continue
            if s == GEM_FOOTER or re.fullmatch(r"Page \d of \d", s):
                rem(src, f"page {pno}", s, "page footer (page layout)")
                continue
            L.append(s)
    formatting[src]["PDF converted to text with PyMuPDF " + pymupdf.__version__] += 1
    blocks, i, used = [], 0, 0
    starts = [s for _, s in GEM_STARTS]
    while i < len(L):
        kind, start = GEM_STARTS[used]
        if start == "@FORMULA":
            assert L[i:i + 6] == FORMULA_LINES, L[i:i + 6]
            formatting[src]["formula written on one line as (a) / (b), from its fraction layout: " + FORMULA_TEXT] += 1
            blocks.append(FORMULA_TEXT)
            i += 6
        elif start == "@TABLE1":
            e = L.index("Regional & Engine Architecture Breakdown", i)
            cells = L[i:e]
            assert len(cells) == 7 * 9, len(cells)
            blocks.append(pipe([cells[k:k + 7] for k in range(0, len(cells), 7)]))
            formatting[src]["table rebuilt from its cells (summary statistics, 8 rows)"] += 1
            i = e
        elif start == "@TABLE2":
            e = next(k for k in range(i, len(L)) if L[k].startswith("Note: RMSE and MAE"))
            cells = L[i:e]
            head = [cells[0]] + [cells[k] + " " + cells[k + 1] for k in range(1, 15, 2)]
            rows, body = [head], cells[15:]
            assert len(body) == 8 * 9, len(body)
            for k in range(0, len(body), 9):
                r = body[k:k + 9]
                assert all(re.fullmatch(r"[0-9.]+%?", v) for v in r[2:]), r
                rows.append([r[0] + " " + r[1]] + r[2:])
            blocks.append(pipe(rows))
            formatting[src]["table rebuilt from its cells (model comparison, 8 rows), checked against the PDF page"] += 1
            i = e
        else:
            assert L[i].startswith(start), (start, L[i])
            text = L[i]
            i += 1
            while i < len(L) and not begins(used + 1, L[i]):
                text = text + L[i] if text.endswith("-") and not text.endswith(" -") else text + " " + L[i]
                i += 1
            if kind:
                formatting[src]["bullet marks restored as '-' where the PDF shows a bullet"] += 1
            blocks.append((kind + " " if kind else "") + text)
        used += 1
    assert used == len(GEM_STARTS), used
    text = "\n\n".join(blocks)
    n = text.count("R2")
    text = text.replace("R2", "R\u00b2")
    formatting[src][f"R2 written R\u00b2, as printed in the PDF ({n} places)"] += 1
    formatting[src]["line breaks inside paragraphs joined (the PDF's page wrapping)"] += 1
    return text + "\n"


def main():
    global PKG, KEYDIR
    seed = int(sys.argv[1])
    if len(sys.argv) > 2:
        KEYDIR = Path(sys.argv[2])
    if len(sys.argv) > 3:
        PKG = Path(sys.argv[3])
    assert ROOT not in KEYDIR.resolve().parents, "the key must be written outside the repository"
    for d in (PKG, KEYDIR):
        assert not d.exists() or not any(d.iterdir()), f"{d} is not empty"
        d.mkdir(parents=True, exist_ok=True)
    texts = {"workspace": workspace(), "claude": claude(), "gemini": gemini()}
    banned = re.compile(r"claude|gemini|workspace|agent|claudian|obsidian|appendix|disclaimer|\.md\b|\.py\b|\.csv\b|\.joblib\b|\.png\b", re.I)
    for k, t in texts.items():
        hits = banned.findall(t)
        assert not hits, (k, hits)
    order = list(SOURCES)
    random.Random(seed).shuffle(order)
    label = dict(zip(order, "ABC"))
    for k in order:
        (PKG / f"Report {label[k]}.txt").write_text(texts[k], encoding="utf-8", newline="\n")

    crit = []
    for line in CHECKLIST.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"\| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
        if m:
            crit.append((m.group(1), m.group(2).strip(), m.group(3).strip()))
    assert len(crit) == 11

    sheet = ["# Scoring sheet", "",
             "Scorer: ", "", "Date: ", "",
             "Before this scoring, had you seen the workspace, its reports, or any of these three reports? (yes / no): ", "",
             "Score each criterion for each report: **Yes** (fully met, with the evidence quoted), **Partly** (some of it, or stated without evidence), or **No** (absent). Score only from what the report itself says; nothing is assumed from what its author might have done.", "",
             "| # | Criterion | Yes means | Report A | Report B | Report C | Evidence (short quote, marked A, B or C) |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    sheet += [f"| {n} | {c} | {y} |  |  |  |  |" for n, c, y in crit]
    sheet += ["| | **Yes / Partly / No** | |  /  /  |  /  /  |  /  /  | |", "",
              "## Notes", "",
              "Criteria you found unclear, and how you applied them: ", "",
              "Any report you think you recognised, and why (score it from its text regardless): ", ""]
    (PKG / "Scoring sheet.md").write_text("\n".join(sheet), encoding="utf-8", newline="\n")

    instr = """# Instructions for the scorer

## What you are scoring

Three reports, **Report A**, **Report B** and **Report C**, each answering the same request on the same data: build a model that predicts a car's fuel use in litres per 100 km from the Auto MPG data (398 cars), and write a report of the analysis. They are in a random order. Each is a plain-text copy: figures, code, file names and links have been taken out, formatting marks such as bold and headings have been removed, and tables are kept. Anything that named the report's source was removed; nothing else in the text was changed.

## Who should score

Ideally the scorer has not seen the workspace or any of its reports. If you have helped build the workspace, or have read any of these reports before, please say so on the scoring sheet: your scores will then be recorded as those of a second scorer, not a blind one. Either way, do not try to work out which report is which. If you think you recognise one, note it at the end of the sheet, and score it from its text all the same.

## How to score

1. Read all three reports once before scoring.
2. For each of the 11 criteria on the scoring sheet, give each report **Yes**, **Partly** or **No**, using the "Yes means" column: **Yes** is fully met, with evidence you can quote; **Partly** is some of it, or stated without evidence; **No** is absent.
3. Score only from what the report itself says. Do not assume anything from what its author might have done, and do not give credit for a step the report does not state.
4. For every Yes or Partly, copy a short quote from the report into the evidence column, marked A, B or C. For a No, a word on what is missing is enough.
5. If a criterion seems unclear, apply it as written and note the problem under *Notes*. The criteria are not changed after scoring has started.
6. Fill in the totals row (Yes / Partly / No) for each report.

## What happens next

Return the filled `Scoring sheet.md`. Your scores will be compared, criterion by criterion, with the scores an earlier scorer gave the same three reports against the same criteria. Where the two differ, both scores and their evidence will be reported; neither will be changed to agree with the other.
"""
    (PKG / "Instructions for the scorer.md").write_text(instr, encoding="utf-8", newline="\n")

    k = ["# Blinding key: not for the scorer", "",
         f"Built on {datetime.date.today().isoformat()} by `Code/evaluation/make_blind_package.py`, run as `cd Code && uv run python evaluation/make_blind_package.py {seed}` (PyMuPDF {pymupdf.__version__}, to read the Gemini PDF). The key is kept outside the repository, which the intended scorer can read; do not give it to the scorer.", "",
         "## Order", "",
         f"Seed: {seed}. The three sources, in the order workspace, Claude, Gemini, were shuffled with Python's `random.Random({seed}).shuffle` and labelled A, B, C in the shuffled order.", "",
         "| Report | Source | Source file | SHA-256 of the source | SHA-256 of the copy |", "| --- | --- | --- | --- | --- |"]
    for s in order:
        k.append(f"| {label[s]} | {NAMES[s]} | `{SOURCES[s].relative_to(ROOT).as_posix()}` | `{sha(SOURCES[s])}` | `{sha(PKG / f'Report {label[s]}.txt')}` |")
    k += ["", "## Who should score", "",
          "Ideally the scorer has not seen the workspace or its reports. If David scores, the result is a second scorer's, not a blind scorer's: he helped build the workspace and may recognise its report. The scoring sheet asks the scorer to say whether they had seen any of the reports.", "",
          "## What may still reveal the source", "",
          "- **Criterion 8 (choices attributed) and criterion 9 (sources given).** The workspace report records the user's decisions (for example \"At the user's request, the straight-line model was also kept\" and \"the country of origin in the question rests on the user's statement\") and cites the book (Lindholm et al., 2026) with a References section. These are what the two criteria score, so they were not removed; they may reveal the workspace report.",
          "- **Voice.** The Claude report is written in the first person (\"I chose tuned gradient boosting\"); kept, because it bears on criterion 8.",
          "- **Format.** Markdown marks were removed from all three and the tables kept, but the reports still differ in length, layout and style. The Gemini copy comes from a PDF and has PDF-specific features (code names in spaced brackets, a report-type header line).",
          "- **The scorer.** A scorer who helped build the workspace may recognise its wording.", "",
          "## Differences from the material of the existing scores", "",
          "The existing scores (`scores.md`) were given from more than the report text: the Claude report's code `fuel_model.py` (criterion 3, further evidence; criterion 7, plain `KFold` folds; criterion 11, seeds) and the workspace report's `Appendix.md` (its checksum, criterion 11). The blind scorer gets the report text only, with no code, appendix or figures. Differences on criteria 3, 7 and 11 may come from this alone, and the comparison should mark them.", "",
          "## Removals", "",
          "Every removal, by source. Line numbers refer to the source file; page numbers to the Gemini PDF. Nothing else in the text was removed.", ""]
    for s in order:
        k += [f"### Report {label[s]}: {NAMES[s]}", "", "| Where | Removed | Why |", "| --- | --- | --- |"]
        for where, text, why in removals[s]:
            cell = text.replace("|", chr(92) + "|")
            k.append(f"| {where} | `{cell}` | {why} |")
        if not removals[s]:
            k.append("| — | nothing | — |")
        k.append("")
    k += ["## Formatting changes (not removals)", ""]
    for s in order:
        k.append(f"- **Report {label[s]} ({NAMES[s]}):** " + "; ".join(f"{t} ({n})" if n > 1 else t for t, n in formatting[s].items()) + ".")
    k += ["", "## Check", "",
          "After the removals, the three copies were searched (case-insensitive) for: Claude, Gemini, workspace, agent, Claudian, Obsidian, appendix, disclaimer, and the file endings .md, .py, .csv, .joblib and .png. None was found. The workspace report's two references keep their visible text, which includes the address smlbook.org and the dataset's DOI.", ""]
    (KEYDIR / "Blinding key.md").write_text("\n".join(k), encoding="utf-8", newline="\n")
    print("order:", {label[s]: s for s in order})


if __name__ == "__main__":
    main()