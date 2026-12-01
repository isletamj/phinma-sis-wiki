# Survey / Feedback client guide (PDF)

The client-facing *Survey / Feedback Module User Guide* — a 20-page US Letter
PDF with a full-page process flowchart. It is a condensed, client-safe version
of the wiki pages under `content/docs/academics/feedback/`, not an export of
them, so wiki changes are **not** picked up automatically: edit `build.py` too.

## Files

| File | What it does |
| --- | --- |
| `build.py` | All content and the flowchart SVG. Writes `guide.html`. Edit this to change the wording. |
| `style.css` | The print stylesheet — technical-manual look: square corners, hairline rules, one teal accent (`--accent`). Edit this to change the design. |
| `render.swift` | Prints `guide.html` to a PDF with macOS WebKit and reports any page whose content overflows its sheet. |
| `pdf2png.swift` | Renders a PDF's pages to PNGs, for checking the result by eye. |
| `links.swift` | Counts the internal links in a PDF (cover cards, contents, footer links). |

`guide.html`, `guide.pdf` and `png/` are generated and git-ignored.

## Build

Needs macOS with Xcode (or the Command Line Tools) for `swift`, and the system
`python3`. No packages to install.

```bash
cd client-guides/survey-feedback
python3 build.py
swift render.swift guide.html guide.pdf
```

`render.swift` prints one number per page, for example `3:-17 4:-3 5:12`. A
**positive** number means that page's content runs past the footer by that many
pixels — shorten the content on that page in `build.py` and rebuild.

To check the pages visually and confirm the links survived:

```bash
mkdir -p png && swift pdf2png.swift guide.pdf png 1.3
swift links.swift guide.pdf
```

## Editing notes

- Pages are fixed sheets, listed in order with `page(...)` calls in `build.py`.
  Page numbers, the contents page, the cover cards and the running header and
  footer are generated from that list — don't hard-code page numbers; use the
  `{p_nps}`-style placeholders resolved near the end of the script.
- Keep it client-facing: no ticket numbers, UAT data or internal history, and
  describe SIS gaps as safe practice rather than as defects.
- Update the edition on the cover (the `Edition` row of the cover's details
  table in `build.py`) when you republish.
- Keep the design plain: no rounded cards, pill badges, coloured circles or
  tinted panels. Hierarchy comes from type weight, rules and spacing.
