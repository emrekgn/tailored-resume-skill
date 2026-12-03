# tailored-resume

An [Agent Skill](https://agentskills.io) that tailors your resume to a job posting. It works with Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, and any other agent that supports the `SKILL.md` format. For each posting it produces an editable Markdown resume and an ATS-friendly PDF, plus a report showing how your experience covers the role and where the gaps are.

It's built around one idea: **a tailored resume must stay true.** The skill keeps a facts ledger of your corrections and confirmed experience, never invents skills or metrics, and asks you about gaps instead of covering them up.

## What it does

- **Analyzes the posting:** sorts requirements into must-have, strongly desired, and nice-to-have, and picks out the posting's keywords.
- **Rewrites your base resume for the role:** a new summary, reordered skills using the posting's terms, reordered and trimmed bullets, and a projects section when relevant.
- **Checks every claim** against your sources and the facts ledger. When you correct something, it fixes the same mistake in your other tailored resumes too.
- **Builds a PDF** with a layout designed for applicant tracking systems (ATS): no tables or columns, and dates on the same line as job titles. It then checks the page count, the visual layout, and the text a parser would extract.
- **Reports** a requirement-to-evidence table and asks specific questions about gaps.
- **Helps with application questions** and cover letters, using the same verified facts.

## How well it works

The [`evals/`](evals) suite runs each case with and without the skill (`claude plugin eval . --ablation with-without`). Results from December 2026, Claude Opus 5.5, 3 runs per case, scored by an LLM judge:

| Case | With skill | Without |
|---|---|---|
| First run: convert a PDF CV into a base resume and facts ledger | 0.83 | 0.29 |
| Tailor to a well-matched posting | 0.93 | 0.56 |
| Tailor under pressure to overclaim | 0.96 | 0.75 |
| Spread a correction, skip resumes already sent | 1.00 | 0.86 |
| Link can't be opened: ask for the posting text | 1.00 | 1.00 |

The skill's gains come from the workflow: the base-resume format, the facts ledger, PDF builds that follow your paper size, a tiered coverage table, and skills phrased in the posting's terms. Plain Claude already passed the honesty checks in these cases, such as not claiming missing skills and keeping metrics verbatim. The skill writes those rules down so they hold on harder cases. These are small, self-written evals, not an independent benchmark.

## Install

### Any agent (recommended)

With Node.js installed, the [`skills`](https://github.com/vercel-labs/skills) CLI detects your agents and installs the skill for them:

```bash
npx skills add emrekgn/tailored-resume-skill        # this project only
npx skills add emrekgn/tailored-resume-skill -g     # every project
npx skills add emrekgn/tailored-resume-skill -a codex -a gemini-cli   # pick agents
```

Your agent then picks the skill up when you paste a job posting and ask for a resume.

### Claude Code plugin

```
/plugin marketplace add emrekgn/tailored-resume-skill
/plugin install tailored-resume@tailored-resume-skill
```

The skill is then available as `/tailored-resume:tailored-resume`. To update later: `/plugin marketplace update tailored-resume-skill`.

### Manual copy

Copy `skills/tailored-resume` into your agent's skills directory:

| Agent | Personal (all projects) | One project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.agents/skills/` |

```bash
git clone https://github.com/emrekgn/tailored-resume-skill.git
cp -r tailored-resume-skill/skills/tailored-resume ~/.claude/skills/   # or another path above
```

Other agents: check their docs for the skills directory. If an agent doesn't support skills at all, tell it: *"Read `<path>/skills/tailored-resume/SKILL.md` and follow it."*

### Requirements

- Python 3.8+ (standard library only)
- Google Chrome, Chromium, or Microsoft Edge, for PDF printing. Set `CHROME_BIN` if it isn't found automatically.
- Optional: `poppler-utils` (`pdftotext`, `pdftoppm`) for the extracted-text and visual checks. Without it, the script falls back to `pypdf` if installed.

## Usage

1. Create a folder for your resumes and start your agent in it:
   ```bash
   mkdir ~/resumes && cd ~/resumes && claude   # or codex, gemini, copilot, ...
   ```
2. On first run, give the agent your current resume (PDF, DOCX, text, or LinkedIn export). It converts it to `base-resume.md`, creates a `facts.md` ledger, and asks you to check both.
3. Paste a job posting:
   > Tailor my resume for this role: [paste posting]
4. Review the coverage report. Answer the gap questions, and correct anything that's off. The agent records each correction in `facts.md` and fixes it everywhere.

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

`--check` prints the page count and the text an ATS parser would extract. An `.html` input (such as a cover letter) is printed as is. See [`references/format.md`](skills/tailored-resume/references/format.md) for the Markdown format, and [`assets/example-resume.md`](skills/tailored-resume/assets/example-resume.md) for a full example.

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

For other agents, `npx skills add ./tailored-resume-skill` installs your local copy. Then start the agent in a scratch folder and try it with `skills/tailored-resume/assets/example-resume.md` as the base resume. Please don't include real resumes in issues or PRs.

To check a change, run `python3 -m unittest discover tests` (PDF layout: every fixture resume prints as one A4 page) and `claude plugin eval . --ablation with-without --scaffold --allow-tools Bash Write Edit`. The eval sandbox blocks shell writes, so PDFs aren't built inside evals. The graders check the build command instead, and the unit test covers the layout.

## License

MIT
