# Academic Scholar Page — Mattia Maiorano

- **Live Website (GitHub Pages)**: [https://mattia-maiorano.github.io/](https://mattia-maiorano.github.io/)
- **Featured Preprint (Zenodo DOI)**: [https://doi.org/10.5281/zenodo.24979025](https://doi.org/10.5281/zenodo.24979025)

A clean, zero-dependency, accessible personal homepage and reusable template built to the highest standards for academic researchers and scholars.

## Features

- **Zero-Build Static Architecture**: Pure semantic HTML5, modern CSS, and progressive-enhancement JavaScript. Deploys directly to GitHub Pages (`.nojekyll` included) with no Ruby, Node, or bundler setup required.
- **Editorial Academic Typography**: Pairs serif headings (`Newsreader` / `Charter` / `Georgia`), sans-serif body (`Inter` / system UI), and monospace metadata (`JetBrains Mono`) with fluid `clamp()` scaling and comfortable `65ch` prose line lengths.
- **Automatic & Manual Dark Mode**: Respects `prefers-color-scheme` by default, prevents flash of unstyled content (FOUC), and provides a two-state header toggle backed by `<meta name="color-scheme">` and `light-dark()` tokens, plus Windows Forced Colors Mode support.
- **Scannable Publications with BibTeX & Abstracts**:
  - Category filtering (`All`, `Selected`, `Journal`, `Conference`, `Preprint`) with live-region count updates.
  - Native `<details>`/`<summary>` abstract disclosures (works even without JavaScript).
  - Native `<dialog>` modal for BibTeX citations with one-click clipboard copy, `Esc` dismissal, and light-dismiss backdrop support.
- **Print-to-CV Ready**: Dedicated `styles/print.css` formats the page as an ink-friendly academic summary when printed or saved as PDF.
- **SEO & Scholarly Discoverability**: Includes Schema.org `Person` JSON-LD, Open Graph tags, `robots.txt`, `sitemap.xml`, and a custom `404.html`.
- **WCAG-Aligned Accessibility**: Skip link, semantic landmarks (`<header>`, `<nav>`, `<main>`, `<aside>`, `<footer>`), sequential heading hierarchy, `prefers-reduced-motion` support, and keyboard-first controls.

## Structure

```text
.
├── index.html          # Main scholar homepage (search for "TEMPLATE:" comments)
├── 404.html            # Custom 404 page
├── styles/
│   ├── tokens.css      # Color-scheme, typography, and spacing tokens
│   ├── main.css        # Layout, components, and native dialog styling
│   └── print.css       # Print / PDF CV stylesheet
├── scripts/
│   └── main.js         # Theme toggle, publication filter, BibTeX dialog, print
├── assets/
│   ├── portrait.svg    # Placeholder portrait (replace with portrait.jpg)
│   └── favicon.svg     # Monogram favicon
├── .nojekyll           # Bypasses Jekyll on GitHub Pages
├── robots.txt
└── sitemap.xml
```

## Customization Checklist

1. **Metadata (`index.html` `<head>`)**: Update `<title>`, `meta[name="description"]`, `link[rel="canonical"]`, Open Graph tags, and the JSON-LD `Person` block.
2. **Portrait & CV (`assets/`)**: Replace `assets/portrait.svg` with your headshot (e.g., `assets/portrait.jpg`, and update the `<img>` `src` in `index.html`) and add your `assets/cv.pdf`.
3. **Profile & Bio (`#about`)**: Fill in your title, affiliation, office, email, bio paragraphs, research interest tags, and academic profile links (Google Scholar, ORCID, GitHub).
4. **News (`#news`)**: Update recent announcements and move older items into the `<details class="news-archive">` block.
5. **Publications (`#publications`)**: Add your papers as `<li class="pub-card">` items with `data-type` (`journal` | `conference` | `preprint`), `data-selected` (`true` | `false`), and `data-bibtex`.
6. **Projects, Teaching & Service (`#research`, `#teaching`)**: Update your active projects, grants, courses, and reviewing service.

## Local Preview

Run any static file server from the repository root:

```sh
python3 -m http.server 8000
```

Then open `http://localhost:8000` in your browser.

## Deploying to GitHub Pages

1. Commit and push your changes to the `main` branch.
2. In your GitHub repository, go to **Settings → Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**, choose `main` and `/ (root)`, and click **Save**.
