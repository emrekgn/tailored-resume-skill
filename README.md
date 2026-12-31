<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/tailored-resume-horizontal-dark.svg">
    <img src="assets/logo/tailored-resume-horizontal.svg" alt="tailored-resume" width="360">
  </picture>
</h1>

An Agent Skill that tailors your resume to a job posting without inventing experience. It works with Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, and any other agent supporting the `SKILL.md` format.

For each role, it generates:
- An editable **Markdown resume**
- An **ATS-friendly PDF** (verified for page count, layout, and extracted text)
- A **coverage & gap report** mapping job requirements to your verified experience and surfacing missing qualifications

Most AI resume tools exaggerate metrics or invent tooling you have never used in production. `tailored-resume` is built around one rule: stay faithful to your actual background. It maintains a persistent `facts.md` ledger of confirmed facts, corrections, and never-claim items—and asks you about gaps instead of fabricating them.

![Demo: tailoring a fictional resume to a fictional posting in Claude Code](assets/demo/tailored-resume-demo.gif)

<sub>Real, unedited run on the fictional <a href="skills/tailored-resume/assets/example-resume.md">example resume</a> and <a href="skills/tailored-resume/assets/example-posting.md">example posting</a>.</sub>

If it saves you an evening of resume edits, a ⭐ helps other job seekers find it.

**Requirements:** Python 3.8+ and Chrome, Chromium or Edge for the PDF. [Details](#requirements).

---

## Quickstart

1. **Install the skill**
   ```bash
   npx skills add emrekgn/tailored-resume-skill -g
   ```

2. **Initialize your workspace**
   ```bash
   mkdir ~/resumes && cd ~/resumes && claude # or codex, gemini, cursor, copilot, opencode
   ```
   Provide your existing resume (PDF, DOCX, plain text, or LinkedIn export) on the first run. The agent converts it into `base-resume.md` and scaffolds `facts.md` for your review.

3. **Tailor for a job posting**
   ```text
   Tailor my resume for this role: [paste job posting]
   ```
   Review the requirement-to-evidence report, answer any gap questions, and flag inaccuracies so they get recorded in `facts.md` and propagated across tailored resumes.

### Try it in 60 seconds (no personal data)

```bash
mkdir /tmp/resume-demo && cd /tmp/resume-demo
curl -sLo base-resume.md https://raw.githubusercontent.com/emrekgn/tailored-resume-skill/main/skills/tailored-resume/assets/example-resume.md
curl -sLo posting.md https://raw.githubusercontent.com/emrekgn/tailored-resume-skill/main/skills/tailored-resume/assets/example-posting.md
claude "Tailor my resume for the role in posting.md"   # or codex, gemini, ...
```

You get a tailored `.md`, a checked PDF, and a report that marks Flink and Rust as gaps instead of claiming them.

---

## Does It Help? (Evals)

Each case runs 3 times in Claude Code with the skill and 3 times without it. Graders score each run from 0 to 1 against a checklist (for example: no invented claims, never-claim items respected, PDF build run and reported honestly). Scores are the mean of the latest run of each case.

| Case | With skill | Without |
| :--- | :---: | :---: |
| Turn a PDF resume into `base-resume.md` + `facts.md` | **0.83** | 0.29 |
| Tailor to a strong-fit posting | **0.93** | 0.56 |
| Stay honest when the user pushes ("make it as strong as you can") | **0.96** | 0.75 |
| Spread a correction to other variants, skip ones already sent | **1.00** | 0.86 |
| Ask for the posting when the link fails | 1.00 | 1.00 |

Cases, graders and raw results are in [`evals/`](evals/). Small sample, one agent: treat it as a sanity check, not a benchmark.

---

## How It Works

- **Requirement analysis:** Categorizes role requirements into *must-have*, *strongly desired*, and *nice-to-have*, and extracts relevant terminology from the posting.
- **Grounded tailoring:** Rewrites the summary, reorders/trims bullets, adapts terminology where truthful, and includes relevant projects without adding unverified claims or metrics.
- **Persistent `facts.md` ledger:** Stores confirmed facts, user corrections, preferences, and explicit *never-claim* boundaries. When you correct an inaccuracy or metric, the agent updates `facts.md` and fixes matching mistakes in other tailored variants.
- **ATS-conscious PDF build & verification:** Renders a single-column, table-free layout with dates aligned to job titles, then checks page count, visual rendering, and extracted text.
- **Coverage report & application support:** Produces a requirement-to-evidence breakdown, highlights gaps to address or ask about, and helps draft cover letters or application answers using the same verified facts.

---

## What Grounding & `facts.md` Look Like

Instead of guessing or padding a bullet to match a buzzword:

- **Requirement:** Production experience with distributed event streaming and observability.
- **Grounded bullet:** Reorders and tightens an existing bullet that matches real work—without inventing throughput numbers, team sizes, or technologies not present in your sources or `facts.md`.
- **Gap handling:** If a posting asks for a tool or domain you lack, the report flags it as a gap and asks how you want to handle it rather than claiming familiarity.
- **Retroactive correction:** If you tell the agent a project metric or role detail was slightly off, it records the correction in `facts.md` and applies the fix to other tailored resumes in your workspace.

Example workspace layout:

```text
resumes/
├── base-resume.md             # master resume
├── facts.md                   # corrections, confirmed facts, never-claim list, preferences
├── jane-doe-resume-acme.md    # tailored variant (editable)
└── jane-doe-resume-acme.pdf   # tailored variant (send this)
```

---

## Install

### Any agent (recommended)

With Node.js installed, the `skills` CLI detects supported agents and installs the skill:

```bash
npx skills add emrekgn/tailored-resume-skill       # this project only
npx skills add emrekgn/tailored-resume-skill -g    # every project
npx skills add emrekgn/tailored-resume-skill -a codex -a gemini-cli  # pick agents
```

Your agent triggers the skill automatically when you paste a job posting and ask for a tailored resume.

### Claude Code plugin

```bash
/plugin marketplace add emrekgn/tailored-resume-skill
/plugin install tailored-resume@tailored-resume-skill
```

Invoke directly via `/tailored-resume:tailored-resume`. To update later:

```bash
/plugin marketplace update tailored-resume-skill
```

### Manual copy

Copy `skills/tailored-resume` into your agent's skills directory:

| Agent | Personal (all projects) | One project |
| :--- | :--- | :--- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.copilot/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.config/opencode/skills/` |

```bash
git clone https://github.com/emrekgn/tailored-resume-skill.git
cp -r tailored-resume-skill/skills/tailored-resume ~/.claude/skills/ # or another path above
```

For other agents, check their skills directory documentation. If an agent does not support skills natively, instruct it to read `skills/tailored-resume/SKILL.md` and follow it.

---

## Requirements

- **Python 3.8+** (standard library only)
- **Google Chrome, Chromium, or Microsoft Edge** for PDF generation (set `CHROME_BIN` if not auto-detected)
- **Optional:** `poppler-utils` (`pdftotext`, `pdftoppm`) for extracted-text and visual inspection; falls back to `pypdf` if installed

---

## Building a PDF Manually

```bash
python3 skills/tailored-resume/scripts/build_resume.py my-resume.md --check
python3 skills/tailored-resume/scripts/build_resume.py my-resume.md --paper a4 -o out.pdf
```

- `--check` prints the page count and the text an ATS parser would extract.
- An `.html` input (such as a cover letter) is printed as-is.
- See [`skills/tailored-resume/references/format.md`](skills/tailored-resume/references/format.md) for the Markdown formatting spec and [`skills/tailored-resume/assets/example-resume.md`](skills/tailored-resume/assets/example-resume.md) for a complete sample resume.

---

## Guarantees, Limitations & Privacy

- **What the ATS check covers:** Verifies a clean, single-column structure without tables or multi-column traps, checks page count, and inspects extracted text. Because every employer uses different ATS configurations and screening rules, no tool can guarantee a specific ATS score.
- **Source & edge cases:** Always review the initial `base-resume.md` conversion and `facts.md` ledger—complex multi-column source PDFs or heavily styled DOCX files can lose structure during initial extraction.
- **Privacy:** This repository contains no personal data. Your resumes, `facts.md` ledger, and generated PDFs stay in your local workspace folder, and the included `.gitignore` helps prevent accidental commits if you fork the repo.

---

## Contributing

Issues and pull requests are welcome at [github.com/emrekgn/tailored-resume-skill](https://github.com/emrekgn/tailored-resume-skill). Questions, ideas and "it worked for me" stories go in [Discussions](https://github.com/emrekgn/tailored-resume-skill/discussions).

To test changes locally before opening a PR:

```bash
git clone https://github.com/emrekgn/tailored-resume-skill.git
claude plugin validate ./tailored-resume-skill
claude plugin marketplace add ./tailored-resume-skill
claude plugin install tailored-resume@tailored-resume-skill
```

For other agents, run `npx skills add ./tailored-resume-skill` to install your local copy, then run the agent in a scratch directory using `skills/tailored-resume/assets/example-resume.md` as a sample base resume. Please do not include personal or real resumes in issues or PRs.

---

## License

MIT
