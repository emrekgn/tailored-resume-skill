# tailored-resume

A [Claude Code](https://code.claude.com) skill that tailors your resume to a job posting. For each posting it produces an editable Markdown resume and an ATS-friendly PDF, plus a report showing how your experience covers the role and where the gaps are.

It's built around one idea: **a tailored resume must stay true.** The skill keeps a facts ledger of your corrections and confirmed experience, never invents skills or metrics, and asks you about gaps instead of covering them up.

## What it does

- **Analyzes the posting:** sorts requirements into must-have, strongly desired, and nice-to-have, and picks out the posting's keywords.
- **Rewrites your base resume for the role:** a new summary, reordered skills using the posting's terms, reordered and trimmed bullets, and a projects section when relevant.
- **Checks every claim** against your sources and the facts ledger. When you correct something, it fixes the same mistake in your other tailored resumes too.
- **Builds a PDF** with a layout designed for applicant tracking systems (ATS): no tables or columns, and dates on the same line as job titles. It then checks the page count, the visual layout, and the text a parser would extract.
- **Reports** a requirement-to-evidence table and asks specific questions about gaps.
- **Helps with application questions** and cover letters, using the same verified facts.

## Install

### As a plugin (recommended)

In Claude Code:

```
/plugin marketplace add emrekgn/tailored-resume-skill
/plugin install tailored-resume@tailored-resume-skill
```

The skill is then available as `/tailored-resume:tailored-resume`. Claude also picks it up automatically when you paste a job posting and ask for a resume.

To update later:

```
/plugin marketplace update tailored-resume-skill
```

### As a standalone skill

Copy the skill folder into your personal skills directory:

```bash
git clone https://github.com/emrekgn/tailored-resume-skill.git
cp -r tailored-resume-skill/skills/tailored-resume ~/.claude/skills/
```

The skill is then available as `/tailored-resume`.

### Requirements

- Python 3.8+ (standard library only)
- Google Chrome, Chromium, or Microsoft Edge, for PDF printing. Set `CHROME_BIN` if it isn't found automatically.
- Optional: `poppler-utils` (`pdftotext`, `pdftoppm`) for the extracted-text and visual checks. Without it, the script falls back to `pypdf` if installed.

## Usage

1. Create a folder for your resumes and start Claude Code in it:
   ```bash
   mkdir ~/resumes && cd ~/resumes && claude
   ```
2. On first run, give Claude your current resume (PDF, DOCX, text, or LinkedIn export). It converts it to `base-resume.md`, creates a `facts.md` ledger, and asks you to check both.
3. Paste a job posting:
   > Tailor my resume for this role: [paste posting]
4. Review the coverage report. Answer the gap questions, and correct anything that's off. Claude records each correction in `facts.md` and fixes it everywhere.

Your folder will look like:

```
resumes/
├── base-resume.md                  # master resume
├── facts.md                        # corrections, confirmed facts, never-claim list, preferences
├── jane-doe-resume-acme.md         # tailored variant (editable)
└── jane-doe-resume-acme.pdf        # tailored variant (send this)
```

### Building a PDF by hand

```bash
python3 skills/tailored-resume/scripts/build_resume.py my-resume.md --check
python3 skills/tailored-resume/scripts/build_resume.py my-resume.md --paper a4 -o out.pdf
```

`--check` prints the page count and the text an ATS parser would extract. See [`references/format.md`](skills/tailored-resume/references/format.md) for the Markdown format, and [`assets/example-resume.md`](skills/tailored-resume/assets/example-resume.md) for a full example.

## Privacy

This repo contains no personal data. Your resumes and `facts.md` stay in your own resume folder, not in the skill. If you fork this repo, the included `.gitignore` keeps resumes, ledgers, and PDFs from being committed by accident.

## Contributing

Issues and pull requests are welcome at github.com/emrekgn/tailored-resume-skill. To test changes locally before opening a PR:

```bash
git clone https://github.com/emrekgn/tailored-resume-skill.git
claude plugin validate ./tailored-resume-skill
claude plugin marketplace add ./tailored-resume-skill
claude plugin install tailored-resume@tailored-resume-skill
```

Then start Claude Code in a scratch folder and try it with `skills/tailored-resume/assets/example-resume.md` as the base resume. Please don't include real resumes in issues or PRs.

## License

MIT
