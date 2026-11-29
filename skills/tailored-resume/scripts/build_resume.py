#!/usr/bin/env python3
"""Render a resume written in the skill's Markdown format to an ATS-friendly PDF.

Uses headless Chrome/Chromium/Edge for printing and only the Python standard library.

Usage:
    python3 build_resume.py resume.md                 # writes resume.pdf next to it
    python3 build_resume.py resume.md --paper a4      # A4 instead of US Letter
    python3 build_resume.py resume.md --check         # also print page count + extracted text
    python3 build_resume.py resume.md --html out.html # also keep the intermediate HTML
    python3 build_resume.py letter.html               # print an HTML page as is (e.g. a cover letter)

Set CHROME_BIN to point at a specific browser binary if auto-detection fails.
"""
import argparse
import html
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

CSS = """
@page{size:%(paper)s;margin:0.45in 0.5in}
body{font-family:Helvetica,Arial,sans-serif;font-size:9.4pt;line-height:1.32;color:#111;margin:0}
h1{font-size:19pt;margin:0 0 2px}
.contact{font-size:8.8pt;color:#333;margin-bottom:6px}
h2{font-size:10.2pt;text-transform:uppercase;letter-spacing:.5px;border-bottom:1.2px solid #111;margin:9px 0 4px;padding-bottom:1px}
p{margin:0 0 3px}
/* skills as plain lines with a hanging indent: tables scramble ATS text extraction */
.skill{padding-left:14px;text-indent:-14px;margin:0 0 1px}
.nw{white-space:nowrap}
/* an entry may split between bullets, but its header stays with the bullets below it */
.role,.loc{break-after:avoid-page}
li,.tech{break-inside:avoid-page}
.tech{break-before:avoid-page}
.entry ul{orphans:2;widows:2}
.role{margin-top:6px}
.loc{font-style:italic;color:#333}
ul{margin:2px 0;padding-left:16px}
li{margin:0 0 1px}
.tech{font-style:italic;color:#444;font-size:8.6pt;margin:2px 0 3px}
"""

BROWSERS = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
    "microsoft-edge", "msedge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def inline(s):
    s = html.escape(s, quote=False)
    # keep hyphenated words on one line; a hyphen at a line break is dropped by text extraction
    s = re.sub(r"\b\w+(?:-\w+)+\b", r'<span class="nw">\g<0></span>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def to_html(lines):
    """Convert the resume Markdown subset to HTML. Returns (title, body)."""
    out, title, section, block, inentry = [], "Resume", None, None, False

    def close_block():
        nonlocal block
        if block:
            out.append(f"</{block}>")
        block = None

    def close_entry():
        nonlocal inentry
        if inentry:
            out.append("</div>")
        inentry = False

    for line in lines:
        line = line.rstrip()
        if line.startswith("# "):
            title = line[2:].strip()
            out.append(f"<h1>{inline(title)}</h1>")
        elif line.startswith("## "):
            close_block()
            close_entry()
            section = line[3:].strip()
            out.append(f"<h2>{inline(section)}</h2>")
        elif not line.strip():
            close_block()
        elif section is None:
            out.append(f'<div class="contact">{inline(line)}</div>')
        elif "skill" in section.lower() and re.match(r"- \*\*(.+?)\*\*:\s", line):
            key, val = re.match(r"- \*\*(.+?)\*\*:\s*(.*)", line).groups()
            close_block()
            out.append(f'<div class="skill"><b>{inline(key)}:</b> {inline(val)}</div>')
        elif re.fullmatch(r"- \*[^*].*\*", line):
            # a fully italic bullet, e.g. "- *Technologies: ...*", is a footnote to the entry
            close_block()
            out.append(f'<div class="tech">{inline(line[2:])}</div>')
        elif line.startswith("- "):
            if block != "ul":
                close_block()
                out.append("<ul>")
                block = "ul"
            out.append(f"<li>{inline(line[2:])}</li>")
        elif line.startswith("**") and " | " in line:
            # entry header: **Title** | Org | [Location |] Dates  (dates last, inline for ATS)
            close_block()
            close_entry()
            parts = [p.strip() for p in line.split(" | ")]
            head = " | ".join(inline(p) for p in parts[:2])
            loc = inline(parts[2]) if len(parts) >= 4 else ""
            dates = inline(parts[-1]) if len(parts) >= 3 else ""
            out.append('<div class="entry">')
            out.append(f'<div class="role">{head}' + (f" | <b>{dates}</b>" if dates else "") + "</div>")
            if loc:
                out.append(f'<div class="loc">{loc}</div>')
            inentry = True
        else:
            close_block()
            out.append(f"<p>{inline(line)}</p>")
    close_block()
    close_entry()
    return title, "\n".join(out)


def find_browser():
    candidates = [os.environ["CHROME_BIN"]] if os.environ.get("CHROME_BIN") else []
    for name in candidates + BROWSERS:
        path = shutil.which(name) or (name if os.path.isfile(name) else None)
        if path:
            return path
    sys.exit("No Chrome/Chromium/Edge found. Install one or set CHROME_BIN to its path. "
             "With --html, the HTML is still written and any browser can print it to PDF.")


def page_count(pdf):
    if shutil.which("pdfinfo"):
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        m = re.search(r"^Pages:\s+(\d+)", info, re.M)
        if m:
            return int(m.group(1))
    try:
        from pypdf import PdfReader
        return len(PdfReader(str(pdf)).pages)
    except ImportError:
        return len(re.findall(rb"/Type\s*/Page(?![s\w])", pdf.read_bytes())) or None


def extracted_text(pdf):
    if shutil.which("pdftotext"):
        return subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
    try:
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(str(pdf)).pages)
    except ImportError:
        return "(install poppler-utils or pypdf to see extracted text)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown", type=pathlib.Path, help="resume .md, or an .html page to print as is")
    ap.add_argument("-o", "--out", type=pathlib.Path, help="output PDF (default: next to the input)")
    ap.add_argument("--paper", choices=["letter", "a4"], default="letter")
    ap.add_argument("--html", type=pathlib.Path, help="also write the intermediate HTML here")
    ap.add_argument("--check", action="store_true", help="print page count and ATS-extracted text")
    args = ap.parse_args()

    md = args.markdown.resolve()
    if md.suffix.lower() in (".html", ".htm"):
        page = md.read_text(encoding="utf-8")
    else:
        title, body = to_html(md.read_text(encoding="utf-8").splitlines())
        page = (
            f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)} - Resume</title>'
            f"<style>{CSS % {'paper': args.paper}}</style></head><body>{body}</body></html>"
        )
    pdf = (args.out or md.with_suffix(".pdf")).resolve()
    if args.html:
        args.html.write_text(page, encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "resume.html"
        src.write_text(page, encoding="utf-8")
        cmd = [find_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
               f"--user-data-dir={tmp}/profile", f"--print-to-pdf={pdf}", src.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            # containers and cloud agents often run as root, where Chrome refuses to start with its sandbox on
            cmd.insert(1, "--no-sandbox")
        pdf.unlink(missing_ok=True)  # so a failed print can't leave a stale PDF that looks current
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=120)
        except subprocess.CalledProcessError as e:
            sys.exit(f"Browser failed (exit {e.returncode}):\n{e.stderr[-2000:]}")
        except subprocess.TimeoutExpired:
            sys.exit("Browser timed out after 120 s while printing the PDF.")
    if not pdf.exists():
        sys.exit(f"Browser exited without writing {pdf}. Try another browser via CHROME_BIN.")
    print(pdf)

    if args.check:
        print(f"Pages: {page_count(pdf)}")
        print("--- extracted text (what an ATS parser reads) ---")
        print(extracted_text(pdf))


if __name__ == "__main__":
    main()
