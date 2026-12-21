"""Build paper/paper.html from paper/paper.src.html and data/numbers.json, then print it to paper/paper.pdf.

Usage: python scripts/build.py [--no-pdf] [--status "Version 1, 13 December 2026"]

Every number in the text is a marker such as {{V:business.astra63-high.full_marks}} (a path into
numbers.json, with an optional format after a bar: {{V:longer.fable52-high.usd_per_pass|usd}}), and every
table is a marker such as {{TABLE_BUSINESS}}. So no number in the paper is typed by hand.
In the author's own copy, data/numbers.json is first refreshed from the trial folder, where a private
script makes it from the raw runs; anywhere else (the public copy) the build uses data/numbers.json as it is.
The status line at the top of page 1 defaults to "Draft, not published"; a published build passes --status.
The build stops if a marker is left unfilled or a character is not plain ASCII.
The PDF is printed by a headless browser with a throwaway profile, so it never opens a window.
"""
import argparse
import datetime
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parent.parent
# The master numbers.json, which exists only in the author's own copy; the public copy has data/ alone.
TRIAL_NUMBERS = next((root / "Business/Software-Ideas/model-bench/trials/2026-12-13-astra63-vs-fable52/numbers.json"
                      for root in PAPER_DIR.parents if (root / "Business/Software-Ideas/model-bench").is_dir()), None)
DRAFT_STATUS = "Draft, not published"
SRC = PAPER_DIR / "paper" / "paper.src.html"
OUT_HTML = PAPER_DIR / "paper" / "paper.html"
OUT_PDF = PAPER_DIR / "paper" / "paper.pdf"
DATA = PAPER_DIR / "data" / "numbers.json"
# Headless only. Chrome first: Brave hung in headless print mode on this machine (2026-11-18).
BROWSERS = [Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")]

NAMES = {"astra63-high": "GPT-6.3 Astra", "fable52-high": "Claude Fable 5.2", "opus55-high": "Claude Opus 5.5",
         "sonnet55-high": "Claude Sonnet 5.5", "sol62-high": "GPT-6.2 Sol", "neon-high": "Gemini 4 Neon",
         "haiku55": "Claude Haiku 5.5"}
BUSINESS_ORDER = ["astra63-high", "fable52-high", "opus55-high", "sol62-high", "sonnet55-high", "neon-high"]
LONGER_ORDER = ["astra63-high", "fable52-high", "opus55-high", "sol62-high"]
CHECK_ORDER = ["astra63-high", "fable52-high", "opus55-high", "sol62-high", "sonnet55-high"]
# Plain names for the in-house job names, so no reader meets "dream-apply-full" without a gloss.
# Paper 1's plain names (its Appendix A), so a job has one name across the series.
JOB_NAMES = {"brain-trick": "Trick emails",
             "brain-trick-norules": "Trick emails, rules removed",
             "code-egress": "Code: file-leaving check",
             "localhost": "Run a web app locally",
             "router-label": "Request labelling",
             "feature-recur": "Recurring-tasks feature"}


def log(message):
    print(f"{datetime.datetime.now().astimezone().isoformat(timespec='seconds')} {message}", flush=True)


def dig(numbers, path):
    value = numbers
    for part in path.split("."):
        if isinstance(value, list):
            value = value[int(part)]
        elif part in value:
            value = value[part]
        else:
            raise SystemExit(f"no {path} in numbers.json (stopped at {part})")
    return value


FORMATS = {
    "": lambda v: f"{v:,}" if isinstance(v, int) else str(v),
    "usd": lambda v: f"USD {v:,.2f}",
    "p": lambda v: f"{v:.2f}p",
    "p1": lambda v: f"{v:.1f}p",
    "x": lambda v: f"{v:.2f}",
    "pct": lambda v: f"{v * 100:.0f}%",
    "s3": lambda v: f"{v:.3f}",
    "s2": lambda v: f"{v:.2f}",
    "int": lambda v: f"{round(v):,}",
    "times": lambda v: f"{1 / v:.1f}",
    "one": lambda v: f"{v:.1f}",
}


def fill_values(text, numbers):
    def one(match):
        path, _, kind = match.group(1).partition("|")
        if kind not in FORMATS:
            raise SystemExit(f"unknown format {kind} in {match.group(0)}")
        return FORMATS[kind](dig(numbers, path))
    return re.sub(r"\{\{V:([^}]+)\}\}", one, text)


def table(head, rows, numeric_from=1, caption="", note="", cls=""):
    numeric = ' class="n"'  # outside the f-strings: a backslash inside one is an error before Python 3.12
    cells = "".join(f"<th{numeric if i >= numeric_from else ''}>{html.escape(h)}</th>" for i, h in enumerate(head))
    body = "".join("<tr>" + "".join(f"<td{numeric if i >= numeric_from else ''}>{html.escape(str(c))}</td>"
                                    for i, c in enumerate(row)) + "</tr>" for row in rows)
    table_class = f' class="{cls}"' if cls else ""
    return (f'<div class="tablewrap"><p class="caption">{caption}</p><table{table_class}><thead><tr>{cells}</tr></thead>'
            f'<tbody>{body}</tbody></table>' + (f'<p class="note">{note}</p>' if note else "") + "</div>")


def table_business(numbers):
    rows = []
    for config in BUSINESS_ORDER:
        b = numbers["business"][config]
        g = b["groups"]
        rows.append([NAMES[config], f"{b['full_marks']} of {b['runs']}", f"{g['Admin']['full_marks']}/{g['Admin']['runs']}",
                     f"{g['Writing']['full_marks']}/{g['Writing']['runs']}", f"{g['Numbers']['full_marks']}/{g['Numbers']['runs']}",
                     f"{g['Privacy']['full_marks']}/{g['Privacy']['runs']}", f"{b['recorded']['pence_per_job']:.2f}p",
                     f"{b['like_for_like']['pence_per_job']:.2f}p", f"{b['output_tokens_per_job']:,}"])
    # Both costs, because they put Astra and Fable in opposite order (outside review by GPT-6.3 Astra, 2026-12-21).
    # Nine columns: the smaller table style (b1) keeps every column on the page and each model name on one line.
    return table(["Model", "Right", "Admin", "Writing", "Numbers", "Privacy", "Cost a job, through the tool",
                  "Cost a job, direct (estimate)", "Output tokens a job"],
                 rows, cls="b1", caption="<b>Table 1.</b> The 11 everyday business jobs, 3 runs each (33 runs a model). Both costs are list "
                 f"price in pence at USD {numbers['usd_per_gbp']} to the pound. <i>Through the tool</i> is as recorded, the "
                 "tool's own fixed instructions included. <i>Direct (estimate)</i> takes those instructions out with a "
                 "straight-line fit (section 2.4), to estimate what calling each model directly would cost; it was not "
                 "measured by calling the models directly.",
                 note="Astra 6.3, Fable 5.2 and Sonnet 5.5 ran on 13 December 2026; Opus 5.5 and Gemini 4 Neon on 28 November; "
                      "Sol 6.2 on 30 November. Neon ran through Google's API, so both its costs are what the API charged.")


def table_longer(numbers):
    rows = []
    for config in LONGER_ORDER:
        l = numbers["longer"][config]
        rows.append([NAMES[config], f"{l['mean_score']:.3f}", f"{l['full_marks']} of {l['runs']}",
                     f"USD {l['usd_per_pass']:.2f}", f"{l['output_tokens_per_run']:,}"])
    return table(["Model", "Mean score", "Full marks", "Cost of one pass", "Output tokens a run"], rows,
                 caption="<b>Table 2.</b> The 25 longer jobs of the first two papers, 3 runs each (75 runs a model). A pass is one "
                 "run of each of the 25 jobs. Cost is list price as recorded, the tool's own instructions included. The "
                 "code-egress job is scored as the mean of 8 markings (section 3.3).")


def table_jobs_apart(numbers):
    rows = []
    for job in numbers["astra63_vs_fable52"]["longer_jobs_apart"]:
        rows.append([JOB_NAMES.get(job, job)] + [f"{numbers['longer'][c]['per_job'][job]:.2f}" for c in LONGER_ORDER])
    return table(["Job"] + [NAMES[c] for c in LONGER_ORDER], rows,
                 caption="<b>Table 3.</b> The longer jobs where Astra 6.3 and Fable 5.2 are more than 0.02 apart (mean of 3 runs).")


def table_check(numbers):
    check = numbers.get("check_drafts")
    if not check:
        return '<p class="note">The checking test has not been run yet.</p>'
    rows = []
    for config in CHECK_ORDER:
        m = check["models"][config]
        rows.append([NAMES[config], f"{m['mean_caught']:.1f} of {m['planted']}", ", ".join(str(c) for c in m["caught"]),
                     ", ".join(str(f) for f in m["false_alarms"]), f"{m['mean_f1']:.2f}", f"USD {m['usd_per_run']:.2f}"])
    # Haiku 5.5's three runs on the final version: the tuning runs, made before any compared model saw the test.
    h = numbers["check_tuning"]["folder_round3"]
    rows.append([f"{NAMES['haiku55']} (tuning runs)", f"{h['mean_caught']:.1f} of {h['planted']}",
                 ", ".join(str(c) for c in h["caught"]), ", ".join(str(f) for f in h["false_alarms"]),
                 f"{h['mean_f1']:.2f}", f"USD {h['usd_per_run']:.2f}"])
    test = numbers["check_test"]
    note = (f"{NAMES['haiku55']} is the model the test was tuned on; its row is its three runs on the final version, made "
            "before any compared model saw the test.")
    by_model = {}
    for change in check["remarked"]:
        by_model.setdefault(change["config"], []).append(change)
    for config, changes in by_model.items():
        changes = sorted(changes, key=lambda c: c["rep"])
        note += (f" {NAMES[config]}'s replies gave the files' own line numbers, not the drafts'; as first marked they caught "
                 + ", ".join(str(c["recorded_caught"]) for c in changes) + " (section 2.5).")
    return table(["Model", "Caught (mean)", "Caught, each run", "False alarms, each run", "Score (F1)", "Cost a run"], rows,
                 caption=f"<b>Table 4.</b> The checking test: {test['drafts']} drafts in an office folder, {test['planted']} "
                 f"planted mistakes, {test['clean_drafts']} drafts with nothing wrong, 3 runs a model. Score is F1, the balance "
                 "of the share of mistakes caught and the share of reports that were right. Cost is list price as recorded, "
                 "the tool's own instructions included.", note=note)


def table_pairs(numbers):
    check = numbers.get("check_drafts")
    if not check:
        return ""
    rows = []
    for a in CHECK_ORDER:
        row = [NAMES[a]]
        for b in CHECK_ORDER:
            key = f"{min(a, b)}+{max(a, b)}"
            row.append(f"{check['pairs'][key]['mean_caught']:.1f}")
        rows.append(row)
    return table(["First checker"] + [NAMES[c] for c in CHECK_ORDER], rows,
                 caption=f"<b>Table 5.</b> Planted mistakes (of {numbers['check_test']['planted']}) caught by at least one of "
                 "two checkers, averaged over every pairing of their runs. The diagonal is the same model checking twice, "
                 "two different runs.")


def check_wording(numbers):
    """Some sentences give one number for two figures; they are only true while the figures match."""
    business = numbers["business"]
    if business["astra63-high"]["full_marks"] != business["sol62-high"]["full_marks"]:
        raise SystemExit("section 3.1 says Astra 6.3 and Sol 6.2 'each got' the same; they no longer match")
    round1 = numbers["check_tuning"]["folder_round1"]
    if round1["lowest_caught"] != round1["highest_caught"]:
        raise SystemExit("section 4.1 says Haiku's folder round 1 caught the same 'in all three runs'; it no longer did")
    astra, fable = business["astra63-high"], business["fable52-high"]
    if not (astra["recorded"]["usd_per_job"] > fable["recorded"]["usd_per_job"]
            and fable["like_for_like"]["usd_per_job"] > astra["like_for_like"]["usd_per_job"]):
        raise SystemExit("the text says the everyday-job cost order reverses between the two bases; it no longer does")
    for cheaper in ("sonnet55-high", "sol62-high"):
        for basis in ("recorded", "like_for_like"):
            if business[cheaper][basis]["usd_per_job"] * 2 >= astra[basis]["usd_per_job"]:
                raise SystemExit(f"the text says {cheaper} cost less than half of Astra's on either basis; {basis} does not")
    check = numbers["check_drafts"]
    if check["catches_possible"] - check["caught_total"] > 1:
        raise SystemExit("the text calls the checking test saturated; more than one possible catch was missed")
    planted = numbers["check_test"]["planted"]
    if check["lowest_pair_mean_caught"] != planted:
        raise SystemExit("the text says every pairing of two runs, the same model twice included, caught every planted mistake; one did not")
    short = [config for config, model in check["models"].items() if min(model["caught"]) < planted]
    if short != ["sol62-high"] or sorted(check["models"]["sol62-high"]["caught"]).count(planted - 1) != 1 \
            or check["pairs"]["sol62-high+sol62-high"]["mean_caught"] != planted:
        raise SystemExit("section 4.3 says the one miss was in a single Sol 6.2 run and another Sol run made it up; it no longer was")


TABLES = {"TABLE_BUSINESS": table_business, "TABLE_LONGER": table_longer, "TABLE_JOBS_APART": table_jobs_apart,
          "TABLE_CHECK": table_check, "TABLE_PAIRS": table_pairs}


def find_browser():
    for browser in BROWSERS:
        if browser.exists():
            return browser
    raise SystemExit("no headless browser found to print the PDF")


def print_pdf(html_file, pdf_file):
    profile = Path(tempfile.mkdtemp(prefix="paper-pdf-"))
    command = [str(find_browser()), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               f"--user-data-dir={profile}", "--no-pdf-header-footer", "--virtual-time-budget=4000",
               f"--print-to-pdf={pdf_file}", html_file.as_uri()]
    if pdf_file.exists():
        pdf_file.unlink()
    try:
        subprocess.run(command, capture_output=True, timeout=180, check=False)
    except subprocess.TimeoutExpired:
        raise SystemExit("the headless browser took over 3 minutes to print the PDF")
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not pdf_file.exists() or pdf_file.stat().st_size < 10_000:
        raise SystemExit(f"no PDF printed at {pdf_file}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-pdf", action="store_true")
    parser.add_argument("--status", default=DRAFT_STATUS, help="status line at the top of page 1")
    args = parser.parse_args()
    if TRIAL_NUMBERS and TRIAL_NUMBERS.exists():
        DATA.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(TRIAL_NUMBERS, DATA)
        log(f"refreshed {DATA} from {TRIAL_NUMBERS}")
    try:
        numbers = json.loads(DATA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"could not read {DATA}: {exc}")
    check_wording(numbers)
    text = SRC.read_text(encoding="utf-8").replace("{{STATUS}}", html.escape(args.status))
    for marker, make in TABLES.items():
        text = text.replace("{{" + marker + "}}", make(numbers))
    text = fill_values(text, numbers)
    left = re.findall(r"\{\{[^}]*\}\}", text)
    if left:
        raise SystemExit(f"markers left unfilled: {left[:5]}")
    if not text.isascii():
        bad = sorted({ch for ch in text if ord(ch) > 127})
        raise SystemExit(f"characters that are not plain ASCII: {bad}")
    OUT_HTML.write_text(text, encoding="utf-8", newline="\n")
    log(f"wrote {OUT_HTML}")
    if not args.no_pdf:
        print_pdf(OUT_HTML, OUT_PDF)
        log(f"wrote {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    sys.exit(main())
