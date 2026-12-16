#!/usr/bin/env python3
"""
Zero-dependency static site builder for Mattia Maiorano's academic homepage.
Reads modular Markdown files from content/ and renders index.html.

Usage:
    python build.py
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT_DIR = ROOT / "content"
OUTPUT_FILE = ROOT / "index.html"
SITEMAP_FILE = ROOT / "sitemap.xml"


def _asset_url(rel_path: str) -> str:
    """Append a short content-hash query string for cache busting."""
    target = ROOT / rel_path
    if not target.is_file():
        return rel_path
    digest = hashlib.sha256(target.read_bytes()).hexdigest()[:8]
    return f"{rel_path}?v={digest}"


def render_inline_md(text: str) -> str:
    """Convert inline Markdown (`code`, **bold**, *italic*, [label](url)) to safe HTML."""
    placeholders: list[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        code_text = html.escape(match.group(1), quote=False)
        token = f"\x00CODE{len(placeholders)}\x00"
        placeholders.append(f"<code>{code_text}</code>")
        return token

    def _stash_link(match: re.Match[str]) -> str:
        label = html.escape(match.group(1), quote=False)
        href = html.escape(match.group(2), quote=True)
        attrs = ' rel="noopener noreferrer"' if href.startswith(("http://", "https://")) else ""
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(f'<a href="{href}"{attrs}>{label}</a>')
        return token

    # Stash inline code first so *, _, and brackets inside code are preserved literally
    with_code = re.sub(r"`([^`]+)`", _stash_code, text.strip())
    # Stash links before escaping so URLs and attributes remain intact
    with_tokens = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _stash_link, with_code)
    escaped = html.escape(with_tokens, quote=False)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)

    for idx, snippet in enumerate(placeholders):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", snippet)
        escaped = escaped.replace(f"\x00PH{idx}\x00", snippet)
    return escaped


def parse_kv_block(lines: list[str]) -> dict[str, str]:
    """Parse simple `key: value` lines into a dictionary."""
    data: dict[str, str] = {}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            data[key.strip()] = val.strip()
    return data


def parse_about(path: Path) -> tuple[dict[str, str], list[str]]:
    """Parse content/about.md into (metadata, bio_paragraphs)."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError(f"{path} must start with YAML-style --- frontmatter ---")
    meta = parse_kv_block(match.group(1).splitlines())
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", match.group(2).strip()) if p.strip()]
    return meta, paragraphs


def parse_news(path: Path) -> list[dict[str, str]]:
    """Parse content/news.md into a list of news items."""
    text = path.read_text(encoding="utf-8").strip()
    items: list[dict[str, str]] = []
    if not text:
        return items

    blocks = re.split(r"(?m)^##\s+", text)
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        header, *rest = block.splitlines()
        if "|" in header:
            dt, label = [part.strip() for part in header.split("|", 1)]
        else:
            dt = label = header.strip()
        body = " ".join(line.strip() for line in rest if line.strip())
        items.append({"datetime": dt, "label": label, "body": body})
    return items


def parse_publications(path: Path) -> list[dict[str, object]]:
    """Parse content/publications.md into structured publication entries."""
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []

    raw_entries = [e.strip() for e in re.split(r"(?m)^---\s*$", text) if e.strip()]
    pubs: list[dict[str, object]] = []

    for entry in raw_entries:
        sections = re.split(r"(?m)^###\s+", entry)
        meta = parse_kv_block(sections[0].splitlines())

        abstract = ""
        bibtex = ""
        highlights: list[str] = []
        videos: list[tuple[str, str, str]] = []
        for sec in sections[1:]:
            sec_title, *sec_lines = sec.splitlines()
            sec_body = "\n".join(sec_lines).strip()
            heading = sec_title.strip().lower()
            if heading == "abstract":
                abstract = " ".join(line.strip() for line in sec_lines if line.strip())
            elif heading == "highlights":
                for line in sec_lines:
                    stripped = line.strip()
                    if stripped.startswith(("- ", "* ")):
                        highlights.append(stripped[2:].strip())
            elif heading == "videos":
                for line in sec_lines:
                    stripped = line.strip().lstrip("-*").strip()
                    if not stripped or "|" not in stripped:
                        continue
                    parts = [p.strip() for p in stripped.split("|", 2)]
                    if len(parts) == 3:
                        videos.append((parts[0], parts[1], parts[2]))
            elif heading == "bibtex":
                code_match = re.search(r"```(?:bibtex)?\s*\n(.*?)\n```", sec_body, re.DOTALL)
                bibtex = code_match.group(1).strip() if code_match else sec_body

        links: list[tuple[str, str]] = []
        for link_match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", meta.get("links", "")):
            links.append((link_match.group(1).strip(), link_match.group(2).strip()))

        pubs.append({
            "title": meta.get("title", ""),
            "url": meta.get("url", ""),
            "doi": meta.get("doi", ""),
            "pdf": meta.get("pdf", ""),
            "year": meta.get("year", ""),
            "date": meta.get("date", meta.get("year", "")),
            "type": meta.get("type", "preprint").lower(),
            "badge": meta.get("badge", meta.get("type", "Preprint").title()),
            "selected": meta.get("selected", "false").lower() == "true",
            "authors": meta.get("authors", ""),
            "citation_authors": [
                a.strip() for a in meta.get("citation_authors", "").split(";") if a.strip()
            ],
            "venue": meta.get("venue", ""),
            "links": links,
            "abstract": abstract,
            "highlights": highlights,
            "videos": videos,
            "bibtex": bibtex,
        })
    return pubs


def parse_research(path: Path) -> list[dict[str, object]]:
    """Parse content/research.md into structured project card dictionaries."""
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []

    projects: list[dict[str, object]] = []
    blocks = re.split(r"(?m)^##\s+", text)
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        header, *rest = block.splitlines()
        link_match = re.match(r"\[([^\]]+)\]\(([^)]+)\)", header.strip())
        if link_match:
            title, url = link_match.group(1).strip(), link_match.group(2).strip()
        else:
            title, url = header.strip(), ""

        kv: dict[str, str] = {}
        bullets: list[str] = []
        desc_lines: list[str] = []
        kv_keys = {
            "tier", "context", "badge", "preprint_url",
            "video", "video_label", "figure", "figure_alt",
            "stack", "thesis", "meta",
        }
        for line in rest:
            stripped = line.strip()
            if not stripped:
                continue
            if ":" in stripped and not stripped.startswith(("- ", "* ")):
                key, val = stripped.split(":", 1)
                key_norm = key.strip().lower()
                if key_norm in kv_keys:
                    kv[key_norm] = val.strip()
                    continue
            if stripped.startswith(("- ", "* ")):
                bullets.append(stripped[2:].strip())
            else:
                desc_lines.append(stripped)

        stack = [s.strip() for s in kv.get("stack", "").split(",") if s.strip()]
        projects.append({
            "title": title,
            "url": url,
            "tier": kv.get("tier", "core").lower(),
            "context": kv.get("context", ""),
            "badge": kv.get("badge", "Code" if url else "Private"),
            "preprint_url": kv.get("preprint_url", ""),
            "video": kv.get("video", ""),
            "video_label": kv.get("video_label", ""),
            "figure": kv.get("figure", ""),
            "figure_alt": kv.get("figure_alt", ""),
            "stack": stack,
            "thesis": kv.get("thesis", " ".join(desc_lines)),
            "bullets": bullets,
            "meta": kv.get("meta", ""),
        })
    return projects


def format_display_date(iso_date: str) -> str:
    """Format YYYY-MM-DD into 'Month D, YYYY'."""
    try:
        dt = datetime.strptime(iso_date, "%Y-%m-%d")
        return f"{dt.strftime('%B')} {dt.day}, {dt.year}"
    except ValueError:
        return iso_date


def build_identity_links(meta: dict[str, str]) -> str:
    """Render the academic identity pill links."""
    items: list[str] = []

    if meta.get("cv"):
        items.append(
            f"""            <li>
              <a class="pill-link" href="{html.escape(meta['cv'], quote=True)}">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14 2 14 8 20 8"></polyline>
                  <line x1="16" y1="13" x2="8" y2="13"></line>
                  <line x1="16" y1="17" x2="8" y2="17"></line>
                </svg>
                Curriculum Vitae (PDF)
              </a>
            </li>"""
        )

    if meta.get("orcid"):
        items.append(
            f"""            <li>
              <a class="pill-link" href="{html.escape(meta['orcid'], quote=True)}" rel="noopener noreferrer">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <circle cx="12" cy="12" r="10"></circle>
                  <line x1="8" y1="11" x2="8" y2="16"></line>
                  <line x1="8" y1="8" x2="8.01" y2="8"></line>
                  <path d="M12 16v-5h2a2.5 2.5 0 0 1 0 5h-2z"></path>
                </svg>
                ORCID
              </a>
            </li>"""
        )

    if meta.get("github"):
        items.append(
            f"""            <li>
              <a class="pill-link" href="{html.escape(meta['github'], quote=True)}" rel="noopener noreferrer">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"></path>
                  <path d="M9 18c-4.51 2-5-2-7-2"></path>
                </svg>
                GitHub
              </a>
            </li>"""
        )

    if meta.get("scholar"):
        items.append(
            f"""            <li>
              <a class="pill-link" href="{html.escape(meta['scholar'], quote=True)}" rel="noopener noreferrer">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M22 10v6M2 10l10-5 10 5-10 5z"></path>
                  <path d="M6 12v5c3 3 9 3 12 0v-5"></path>
                </svg>
                Google Scholar
              </a>
            </li>"""
        )

    return "\n".join(items)


def build_citation_meta(pubs: list[dict[str, object]], base_url: str) -> str:
    """Render Highwire Press / Google Scholar meta tags for the featured publication."""
    target = next((p for p in pubs if p.get("pdf") or p.get("doi")), None)
    if not target:
        return ""

    tags: list[str] = []
    title = str(target.get("title", "")).strip()
    if title:
        tags.append(f'  <meta name="citation_title" content="{html.escape(title, quote=True)}">')

    for author in target.get("citation_authors", []):  # type: ignore[attr-defined]
        tags.append(f'  <meta name="citation_author" content="{html.escape(str(author), quote=True)}">')

    pub_date = str(target.get("date", "")).strip().replace("-", "/")
    if pub_date:
        tags.append(f'  <meta name="citation_publication_date" content="{html.escape(pub_date, quote=True)}">')

    pdf_rel = str(target.get("pdf", "")).strip().lstrip("/")
    if pdf_rel:
        pdf_url = f"{base_url.rstrip('/')}/{pdf_rel}"
        tags.append(f'  <meta name="citation_pdf_url" content="{html.escape(pdf_url, quote=True)}">')

    doi = str(target.get("doi", "")).strip()
    if doi:
        tags.append(f'  <meta name="citation_doi" content="{html.escape(doi, quote=True)}">')

    if not tags:
        return ""
    return "  <!-- Google Scholar / Citation Metadata -->\n" + "\n".join(tags) + "\n\n"


def build_html() -> str:
    meta, bio_paragraphs = parse_about(CONTENT_DIR / "about.md")
    news_items = parse_news(CONTENT_DIR / "news.md")
    pubs = parse_publications(CONTENT_DIR / "publications.md")
    projects = parse_research(CONTENT_DIR / "research.md")

    interests = [i.strip() for i in meta.get("interests", "").split(",") if i.strip()]
    same_as = [u for u in (meta.get("github"), meta.get("orcid"), meta.get("scholar")) if u]
    base_url = meta.get("url", "https://mattia-maiorano.github.io/")
    portrait_path = meta.get("portrait", "assets/portrait.jpg")
    og_image = f"{base_url.rstrip('/')}/{portrait_path.lstrip('/')}"

    schema_data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": meta["name"],
        "jobTitle": meta["subtitle"],
        "affiliation": {
            "@type": "Organization",
            "name": meta.get("affiliation_org", meta["affiliation"]),
        },
        "url": base_url,
        "sameAs": same_as,
        "knowsAbout": interests,
    }
    schema_json = "\n    ".join(json.dumps(schema_data, indent=2).splitlines())

    bio_html = "\n".join(
        f"            <p>\n              {render_inline_md(p)}\n            </p>"
        for p in bio_paragraphs
    )

    interests_html = "\n".join(
        f'            <li class="interest-tag">{html.escape(tag)}</li>'
        for tag in interests
    )

    news_html = "\n".join(
        f"""        <li class="news-item">
          <time class="news-date" datetime="{html.escape(item['datetime'], quote=True)}">{html.escape(item['label'])}</time>
          <p class="news-text">
            {render_inline_md(item['body'])}
          </p>
        </li>"""
        for item in news_items
    )

    pub_cards_html: list[str] = []
    for pub in pubs:
        links_html = "\n".join(
            f'            <a class="pub-action-link" href="{html.escape(href, quote=True)}" rel="noopener noreferrer">{html.escape(label)}</a>'
            for label, href in pub["links"]  # type: ignore[index]
        )
        bibtex_btn = ""
        if pub["bibtex"]:
            bibtex_btn = f"""            <button
              type="button"
              class="pub-action-btn"
              data-bibtex-trigger
              data-bibtex-title="{html.escape(str(pub['title']), quote=True)}"
              data-bibtex="{html.escape(str(pub['bibtex']), quote=True)}"
            >
              BibTeX
            </button>"""

        highlights_block = ""
        pub_highlights: list[str] = pub["highlights"]  # type: ignore[assignment]
        if pub_highlights:
            hl_items = "\n".join(
                f"              <li>{render_inline_md(item)}</li>"
                for item in pub_highlights
            )
            highlights_block = f"""          <ul class="pub-highlights">
{hl_items}
          </ul>"""

        abstract_block = ""
        if pub["abstract"]:
            abstract_block = f"""          <details class="pub-abstract">
            <summary>Abstract</summary>
            <p>
              {render_inline_md(str(pub['abstract']))}
            </p>
          </details>"""

        videos_block = ""
        pub_videos: list[tuple[str, str, str]] = pub["videos"]  # type: ignore[assignment]
        if pub_videos:
            video_cards = "\n".join(
                f"""              <figure class="pub-video-card">
                <video controls preload="metadata" playsinline src="{html.escape(src, quote=True)}"></video>
                <figcaption>
                  <strong>{html.escape(label)}</strong>
                  <span>{html.escape(caption)}</span>
                </figcaption>
              </figure>"""
                for label, src, caption in pub_videos
            )
            videos_block = f"""          <details class="pub-videos">
            <summary>Demo Videos ({len(pub_videos)})</summary>
            <div class="pub-video-grid">
{video_cards}
            </div>
          </details>"""

        title_inner = html.escape(str(pub["title"]))
        if pub["url"]:
            title_html = f'<a href="{html.escape(str(pub["url"]), quote=True)}" rel="noopener noreferrer">\n              {title_inner}\n            </a>'
        else:
            title_html = title_inner

        pub_cards_html.append(
            f"""        <li class="pub-card" data-type="{html.escape(str(pub['type']), quote=True)}" data-selected="{'true' if pub['selected'] else 'false'}">
          <div class="pub-meta-row">
            <time class="pub-year" datetime="{html.escape(str(pub['date']), quote=True)}">{html.escape(str(pub['year']))}</time>
            <span class="pub-type-badge">{html.escape(str(pub['badge']))}</span>
          </div>

          <h3 class="pub-title">
            {title_html}
          </h3>

          <p class="pub-authors">
            {render_inline_md(str(pub['authors']))}
          </p>
          <p class="pub-venue">
            {render_inline_md(str(pub['venue']))}
          </p>

          <div class="pub-actions">
{links_html}
{bibtex_btn}
          </div>

{highlights_block}
{abstract_block}
{videos_block}
        </li>"""
        )

    pub_total = len(pubs)
    pub_noun = "publication" if pub_total == 1 else "publications"
    pub_count_text = f"Showing {pub_total} of {pub_total} {pub_noun}"
    pub_controls_html = ""
    if pub_total >= 4:
        pub_controls_html = f"""      <div class="pub-controls">
        <div class="filter-group" role="group" aria-label="Filter publications by category">
          <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All</button>
          <button type="button" class="filter-btn" data-filter="selected" aria-pressed="false">Selected</button>
          <button type="button" class="filter-btn" data-filter="journal" aria-pressed="false">Journal</button>
          <button type="button" class="filter-btn" data-filter="conference" aria-pressed="false">Conference</button>
          <button type="button" class="filter-btn" data-filter="preprint" aria-pressed="false">Preprint</button>
        </div>

        <p class="pub-count" id="pub-count" aria-live="polite">{pub_count_text}</p>
      </div>
"""

    def _render_project_card(proj: dict[str, object]) -> str:
        title_str = str(proj["title"])
        url_str = str(proj["url"])
        context_str = str(proj["context"])
        badge_str = str(proj["badge"])
        preprint_url = str(proj["preprint_url"])
        video_src = str(proj["video"])
        video_label = str(proj["video_label"])
        figure_src = str(proj["figure"])
        figure_alt = str(proj["figure_alt"])
        thesis_str = str(proj["thesis"])
        bullets_list: list[str] = proj["bullets"]  # type: ignore[assignment]
        stack_list: list[str] = proj["stack"]  # type: ignore[assignment]

        media_html = ""
        if video_src:
            caption_attr = f' aria-label="{html.escape(video_label or title_str, quote=True)}"'
            media_html = f'\n          <div class="project-video-wrap">\n            <video autoplay loop muted playsinline controls preload="metadata" src="{html.escape(video_src, quote=True)}"{caption_attr}></video>\n          </div>'

        title_html = (
            f'<a href="{html.escape(url_str, quote=True)}" rel="noopener noreferrer">{html.escape(title_str)}</a>'
            if url_str
            else html.escape(title_str)
        )

        badges: list[str] = []
        if preprint_url:
            badges.append(
                f'<a class="project-badge project-badge-accent" href="{html.escape(preprint_url, quote=True)}" rel="noopener noreferrer">Preprint</a>'
            )
        if url_str:
            badges.append(
                f'<a class="project-badge" href="{html.escape(url_str, quote=True)}" rel="noopener noreferrer">{html.escape(badge_str)}</a>'
            )
        elif badge_str:
            badges.append(f'<span class="project-badge project-badge-muted">{html.escape(badge_str)}</span>')

        badges_html = f'<div class="project-badges">{"".join(badges)}</div>' if badges else ""
        context_html = f'\n          <p class="project-context">{html.escape(context_str)}</p>' if context_str else ""

        bullets_html = ""
        if bullets_list:
            items = "\n".join(f"            <li>{render_inline_md(b)}</li>" for b in bullets_list)
            bullets_html = f'\n          <ul class="project-bullets">\n{items}\n          </ul>'

        stack_html = ""
        if stack_list:
            pills = "".join(f'<li class="stack-pill">{html.escape(s)}</li>' for s in stack_list)
            stack_html = f'\n          <ul class="project-stack" aria-label="Tech stack">{pills}</ul>'

        cover_html = ""
        card_class = "project-card"
        if figure_src:
            card_class = "project-card project-card-has-cover"
            alt_text = html.escape(figure_alt or f"{title_str} preview", quote=True)
            cover_html = f'\n          <div class="project-cover">\n            <img src="{html.escape(figure_src, quote=True)}" alt="{alt_text}" loading="lazy" decoding="async">\n          </div>'

        return f"""        <article class="{card_class}">{cover_html}
          <div class="project-card-body">
            <div class="project-header">
              <h3>{title_html}</h3>
              {badges_html}
            </div>{context_html}
            <p class="project-thesis">{render_inline_md(thesis_str)}</p>{bullets_html}{media_html}{stack_html}
          </div>
        </article>"""

    core_projects = [p for p in projects if p.get("tier") == "core"]
    systems_projects = [p for p in projects if p.get("tier") != "core"]
    core_projects_html = "\n\n".join(_render_project_card(p) for p in core_projects)
    systems_projects_html = "\n\n".join(_render_project_card(p) for p in systems_projects)

    last_updated = meta.get("last_updated") or datetime.now().strftime("%Y-%m-%d")
    last_updated_display = format_display_date(last_updated)
    current_year = last_updated[:4]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <!-- Color Scheme & FOUC Prevention (must remain before stylesheets) -->
  <meta name="color-scheme" content="light dark">
  <script>
    try {{
      const savedTheme = localStorage.getItem("color-scheme");
      if (savedTheme === "light" || savedTheme === "dark") {{
        document.querySelector('meta[name="color-scheme"]').content = savedTheme;
      }}
    }} catch {{}}
  </script>

  <!-- Primary Metadata -->
  <title>{html.escape(meta['site_title'])}</title>
  <meta name="description" content="{html.escape(meta['meta_description'], quote=True)}">
  <meta name="author" content="{html.escape(meta['name'], quote=True)}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{html.escape(base_url, quote=True)}">
  <meta name="google-site-verification" content="l6ix18vDv1JW7SPToI1IV8_-YJTv0iimnTuBcKVf6xE" />

{build_citation_meta(pubs, base_url)}  <!-- Open Graph / Social Sharing -->
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{html.escape(meta['site_title'], quote=True)}">
  <meta property="og:description" content="{html.escape(meta['og_description'], quote=True)}">
  <meta property="og:url" content="{html.escape(base_url, quote=True)}">
  <meta property="og:image" content="{html.escape(og_image, quote=True)}">
  <meta name="twitter:card" content="summary">

  <!-- Favicon -->
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">

  <!-- Typography -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">

  <!-- Stylesheets -->
  <link rel="stylesheet" href="{_asset_url('styles/tokens.css')}">
  <link rel="stylesheet" href="{_asset_url('styles/main.css')}">
  <link rel="stylesheet" href="{_asset_url('styles/print.css')}" media="print">

  <!-- Schema.org Structured Data -->
  <script type="application/ld+json">
    {schema_json}
  </script>
</head>
<body>
  <a href="#main-heading" class="skip-link">Skip to main content</a>

  <header class="site-header">
    <div class="container header-inner">
      <a href="#top" class="site-brand">{html.escape(meta['name'])}</a>

      <div class="header-controls">
        <nav class="primary-nav" aria-label="Primary">
          <ul>
            <li><a href="#about">About</a></li>
            <li><a href="#news">News</a></li>
            <li><a href="#publications">Publications</a></li>
            <li><a href="#research">Research</a></li>
          </ul>
        </nav>

        <button
          type="button"
          class="theme-toggle"
          id="theme-toggle"
          aria-label="Toggle color scheme"
        >
          <span class="state-light">
            <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="12" cy="12" r="4"></circle>
              <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>
            </svg>
            <span class="visually-hidden">Switch to light mode</span>
          </span>
          <span class="state-dark">
            <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"></path>
            </svg>
            <span class="visually-hidden">Switch to dark mode</span>
          </span>
        </button>
      </div>
    </div>
  </header>

  <main id="top" class="container">
    <!-- ====================================================================
         1. Profile & Biography
         ==================================================================== -->
    <section id="about" class="page-section" aria-labelledby="main-heading">
      <div class="hero-grid">
        <aside class="portrait-card" aria-label="Profile photo and contact details">
          <div class="portrait-frame">
            <img
              src="{html.escape(portrait_path, quote=True)}"
              alt="{html.escape(meta['portrait_alt'], quote=True)}"
              width="{html.escape(meta['portrait_width'], quote=True)}"
              height="{html.escape(meta['portrait_height'], quote=True)}"
              fetchpriority="high"
            >
          </div>

          <dl class="contact-meta">
            <dt>Email</dt>
            <dd><a href="mailto:{html.escape(meta['email'], quote=True)}">{html.escape(meta['email'])}</a></dd>
            <dt>Location</dt>
            <dd>{html.escape(meta['location'])}</dd>
          </dl>
        </aside>

        <div>
          <h1 id="main-heading" tabindex="-1">{html.escape(meta['name'])}</h1>
          <p class="hero-subtitle">{html.escape(meta['subtitle'])}</p>
          <p class="hero-affiliation">{html.escape(meta['affiliation'])}</p>

          <div class="hero-bio">
{bio_html}
          </div>

          <h2 class="visually-hidden">Research Interests</h2>
          <ul class="interests-list" aria-label="Research interests">
{interests_html}
          </ul>

          <!-- Academic Identity Links -->
          <ul class="identity-links" aria-label="Academic profiles and CV">
{build_identity_links(meta)}
          </ul>
        </div>
      </div>
    </section>

    <!-- ====================================================================
         2. News & Updates
         ==================================================================== -->
    <section id="news" class="page-section" aria-labelledby="news-heading">
      <h2 id="news-heading">News</h2>

      <ul class="news-list">
{news_html}
      </ul>
    </section>

    <!-- ====================================================================
         3. Publications & Preprints
         ==================================================================== -->
    <section id="publications" class="page-section" aria-labelledby="publications-heading">
      <h2 id="publications-heading">Publications</h2>

{pub_controls_html}      <ol class="pub-list" id="pub-list">
{chr(10).join(pub_cards_html)}
      </ol>
    </section>

    <!-- ====================================================================
         4. Research Projects & Open-Source Software
         ==================================================================== -->
    <section id="research" class="page-section" aria-labelledby="research-heading">
      <h2 id="research-heading">Research &amp; Engineering</h2>

      <div class="project-tier">
        <h3 class="tier-heading">Core Research &amp; Embodied Systems</h3>
        <div class="projects-grid">
{core_projects_html}
        </div>
      </div>

      <div class="project-tier">
        <h3 class="tier-heading">Perception &amp; High-Performance Computing</h3>
        <div class="projects-grid">
{systems_projects_html}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>
        &copy; <time datetime="{html.escape(current_year, quote=True)}">{html.escape(current_year)}</time> {html.escape(meta['name'])} ·
        Last updated <time datetime="{html.escape(last_updated, quote=True)}">{html.escape(last_updated_display)}</time>
      </p>

      <div class="footer-actions">
        <button type="button" class="text-btn" id="print-cv-btn">Print / Save as PDF</button>
        <a href="{html.escape(meta['source_repo'], quote=True)}" rel="noopener noreferrer">Source</a>
      </div>
    </div>
  </footer>

  <!-- Native Modal Dialog for BibTeX Citations -->
  <dialog id="bibtex-dialog" closedby="any" aria-labelledby="bibtex-dialog-title">
    <div class="dialog-inner">
      <div class="dialog-header">
        <h1 id="bibtex-dialog-title" class="dialog-title">BibTeX Citation</h1>
        <form method="dialog">
          <button type="submit" class="dialog-close-btn">Close</button>
        </form>
      </div>

      <p id="bibtex-paper-title" class="item-sub"></p>

      <pre class="bibtex-pre" role="region" aria-label="BibTeX entry" tabindex="0"><code id="bibtex-code"></code></pre>

      <div class="dialog-footer">
        <span class="copy-status" id="copy-status" aria-live="polite"></span>
        <button type="button" class="btn-primary" id="copy-bibtex-btn" autofocus>Copy BibTeX</button>
      </div>
    </div>
  </dialog>

  <script src="scripts/main.js" defer></script>
</body>
</html>
"""


def build_sitemap(
    meta: dict[str, str],
    pubs: list[dict[str, object]],
    last_updated: str,
) -> str:
    """Render sitemap.xml for the homepage and any existing local PDFs."""
    base_url = meta.get("url", "https://mattia-maiorano.github.io/").rstrip("/") + "/"
    entries: list[tuple[str, str, str]] = [(base_url, last_updated, "1.0")]
    seen = {base_url}

    for pub in pubs:
        pdf_rel = str(pub.get("pdf", "")).strip().lstrip("/")
        if not pdf_rel or not (ROOT / pdf_rel).is_file():
            continue
        loc = f"{base_url}{pdf_rel}"
        if loc in seen:
            continue
        seen.add(loc)
        pub_date = str(pub.get("date", "")).strip() or last_updated
        entries.append((loc, pub_date, "0.8"))

    cv_rel = meta.get("cv", "").strip().lstrip("/")
    if cv_rel and (ROOT / cv_rel).is_file():
        loc = f"{base_url}{cv_rel}"
        if loc not in seen:
            seen.add(loc)
            entries.append((loc, last_updated, "0.7"))

    url_blocks = [
        "  <url>\n"
        f"    <loc>{html.escape(loc)}</loc>\n"
        f"    <lastmod>{html.escape(lastmod)}</lastmod>\n"
        f"    <priority>{priority}</priority>\n"
        "  </url>"
        for loc, lastmod, priority in entries
    ]
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_blocks)
        + "\n</urlset>\n"
    )


def main() -> None:
    meta, _ = parse_about(CONTENT_DIR / "about.md")
    pubs = parse_publications(CONTENT_DIR / "publications.md")
    last_updated = meta.get("last_updated") or datetime.now().strftime("%Y-%m-%d")

    rendered = build_html()
    OUTPUT_FILE.write_text(rendered, encoding="utf-8")
    SITEMAP_FILE.write_text(build_sitemap(meta, pubs, last_updated), encoding="utf-8")
    print(f"Generated {OUTPUT_FILE.name} and {SITEMAP_FILE.name} from {CONTENT_DIR.name}/")


if __name__ == "__main__":
    main()
