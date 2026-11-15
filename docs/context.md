# Industrial Mind & Code website maintenance context

Last reviewed: 2026-11-15

## Purpose and authority

Industrial Mind & Code is Siddharth Srinivasan's independent industrial-AI
research site. The public repository is
`SiddharthSrinivasan89/industrial-mind-and-code`, and GitHub Pages publishes the
contents of `docs/` to `https://www.industrialmindandcode.ai/`.

Research claims must be derived from the authoritative experiment artifacts in
`experiments/`. The HTML articles are reader-facing presentations of that
evidence, not the scientific source of truth.

## Current site stock

- Static, dependency-free HTML and CSS; there is no build step or client-side
  JavaScript.
- `docs/index.html` is the homepage.
- `docs/blog/index.html` is the reverse-chronological article archive.
- `docs/blog/*.html` contains 17 published articles.
- `docs/site.css` supplies the shared responsive layout and automatic light/dark
  color scheme.
- `docs/images/` contains the shared portrait and article figures.
- `docs/CNAME` binds the custom domain; `docs/.nojekyll` keeps publication as a
  plain static site.

The homepage intentionally contains exactly three editorially selected cards in
the `Featured work` section. As of this review they are, in order:

1. Three Decision Models on Industrial Sensor–Failure Knowledge
2. Grok 4.7 for PCB Inspection With and Without Reference Images
3. Sonnet 5.5 vs Opus 5.5: Industrial Answers and Output Format

The full archive remains chronological and is not reduced when an article leaves
the homepage's featured set.

## Editorial and implementation conventions

- Keep prose neutral, readable, evidence-linked, and appropriately limited to
  the tested setting.
- Keep hypotheses, measurements, and interpretation distinct. Do not turn
  benchmark agreement into a deployment-readiness or real-world safety claim.
- Add a new article to `docs/blog/`, add its chronological archive card to
  `docs/blog/index.html`, and update the three homepage features deliberately.
- Reuse the existing header, footer, teaser, metadata, link, and article markup.
  Keep navigation and the About section consistent across pages.
- Use relative internal links and one canonical HTTPS URL per public page.
- Preserve accessibility basics: one `h1`, unique IDs, a skip link, meaningful
  image alt text, keyboard-usable links, and responsive layouts without overflow.
- Do not place credentials, private review traces, provider request logs, or
  unpublished research evidence anywhere under `docs/`.

## Maintenance and publication workflow

1. Refresh `origin/main` and confirm the checkout is clean before editing.
2. Verify new article text and numerical claims against the experiment's
   authoritative public artifacts.
3. Make the smallest scoped HTML/CSS change and inspect the diff for unrelated
   files.
4. Run the existing structural/link checks and relevant experiment replay tests.
5. Check the homepage and affected article at narrow mobile and desktop widths in
   both light and dark color schemes when rendering tools are available.
6. Commit and push the focused change to `main`.
7. Wait for GitHub Pages to finish, then confirm the deployed revision and compare
   live page bytes or content with the committed files before reporting success.

GitHub Pages can remain in a building state briefly after a push. A successful
push is not by itself proof that the public site has updated.
