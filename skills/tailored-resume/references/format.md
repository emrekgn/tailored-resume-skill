# Resume Markdown format

`scripts/build_resume.py` parses a small, fixed subset of Markdown. Keep to it exactly. Anything outside it renders as a plain paragraph.

## Structure

```markdown
# Full Name
email | linkedin.com/in/handle | github.com/handle | City, Country (Remote)

## Professional Summary
One paragraph, 3–6 sentences.

## Technical Skills
- **Row label**: item, item, item
- **Another label**: item, item

## Experience

**Job Title** | Company · Employment type | Location | Mon YYYY – Mon YYYY
- Achievement bullet
- Achievement bullet
- *Technologies: item, item, item*

## Open Source
- **project-name**: one line on what it is and why it matters

## Education
**Degree** | School | MM/YYYY
Thesis or publication lines as plain text.

## Certificates & Courses
Provider: Course A; Course B
```

## Rules

- **`# Name`:** the first line, and also the PDF title.
- **Contact line:** every line before the first `##` heading renders as the contact line. Separate items with ` | `.
- **`## Section`:** any heading works. Sections are rendered in the order written.
- **Skill rows:** in a section whose heading contains "Skill", lines of the form `- **Label**: values` render as one ATS-friendly `Label: values` line each.
- **Entry headers:** a line starting with `**` and containing ` | ` is an entry header (a job, a degree).
  - **4 parts:** `Title | Org | Location | Dates`. Location renders on its own line in italics.
  - **3 parts:** `Title | Org | Dates`.
  - The last part is always treated as the dates, and they stay on the same line as the title so an ATS keeps them together.
- **Italic bullet:** a bullet that is entirely italic, such as `- *Technologies: ...*`, renders as a small italic footnote under the entry.
- **Other `- ` lines:** normal bullets.
- **Inline markup:** only `**bold**` and `*italic*`. Markdown links render as literal text, so write `github.com/handle` instead of `[GitHub](https://...)`.
- **Blank lines:** separate blocks.

## Example

See `assets/example-resume.md` (relative to the skill's root) for a complete, fictional resume in this format.
