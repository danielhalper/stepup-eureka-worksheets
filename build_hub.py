#!/usr/bin/env python3
"""Builds the unified, team-shareable Step Up Tutoring Eureka Worksheet interface (index.html)
directly from the four verified standalone worksheet HTML files so there is a single source of truth.
"""

from pathlib import Path
import re

ROOT = Path("/Users/danielhalper/.gemini/antigravity/scratch/stepup-eureka-worksheets")

LESSONS = [
    {
        "slug": "proportionality",
        "tab_short": "1 · Constant of Proportionality",
        "tab_meta": "G7 M1 · 4 pp",
        "title": "The Pack Shop: Finding the Constant of Proportionality",
        "eureka": "Eureka Math G7 Module 1 (L7–10) · 7.RP.A.2",
        "source_file": "01-constant-of-proportionality.html",
        "pdf_file": "pdfs/01-constant-of-proportionality.pdf",
        "source_origin": "Step Up Portal Redesign",
        "pages": ["1 · See It First", "2 · Tables & Graphs", "3 · Graphs & Equations", "4 · Connect & Check"],
        "notes": [
            "<strong>Visual intuition before formulas:</strong> Opens with an illustrated 2-pack → 1-pack split instead of a dense 7-bullet vocabulary wall.",
            "<strong>Eureka ratio table &amp; graph landmarks:</strong> Adds the signature <code>× k</code> multiplier column, bonus forward-prediction row, origin <code>(0, 0)</code> check, and dashed trace to <code>(1, k)</code>.",
            "<strong>Fixed layout bugs + deeper transfer:</strong> Eliminates clipped axis labels and overlapping <code>(4, 12)</code> text, and adds a 4-representation synthesis plus a <em>Spot the Mistake!</em> card targeting the <code>x ÷ y</code> trap."
        ],
    },
    {
        "slug": "rational-numbers",
        "tab_short": "2 · Rational Numbers",
        "tab_meta": "G7 M2 · 4 pp",
        "title": "Four Operations with Rational Numbers",
        "eureka": "Eureka Math G7 Module 2 (L1–15) · 7.NS.A.1–2",
        "source_file": "02-four-operations-rational-numbers.html",
        "pdf_file": "pdfs/02-four-operations-rational-numbers.pdf",
        "source_origin": "Step Up Portal Redesign",
        "pages": ["1 · Add & Subtract Guide", "2 · Add & Subtract Practice", "3 · Multiply & Divide", "4 · Real World & Review"],
        "notes": [
            "<strong>Un-crammed into two calm halves:</strong> Separates Adding/Subtracting (Pages 1–2) from Multiplying/Dividing (Pages 3–4) so students learn one concept and immediately practice it.",
            "<strong>Conceptual intuition + complete examples:</strong> Explains <em>why</em> subtracting a negative moves right (removing debt + Eureka vector arrows) and adds previously missing worked examples for decimal addition and unit-form decimal division.",
            "<strong>Generous student workspace:</strong> Replaces cramped inline blanks with dotted scratchpads, sign-first circles, a Denver temperature-drop story, and a pocket reference strip."
        ],
    },
    {
        "slug": "two-step-equations",
        "tab_short": "3 · Two-Step Equations",
        "tab_meta": "G7 M3 · 4 pp",
        "title": "Solve Two-Step Equations",
        "eureka": "Eureka Math G7 Module 3 (L7–9) · 7.EE.B.4a",
        "source_file": "03-solve-two-step-equations.html",
        "pdf_file": "pdfs/03-solve-two-step-equations.pdf",
        "source_origin": "Portal Grade 7, Lesson 14",
        "pages": ["1 · Tape Diagram & Moves", "2 · Practice & Two Roads", "3 · Fractions & Negatives", "4 · Real World & Review"],
        "notes": [
            "<strong>Visual 'why' behind inverse order:</strong> Opens with a 3-stage Eureka tape diagram for <code>4x + 6 = 26</code> so peeling off <code>+ 6</code> before dividing by <code>4</code> is immediately obvious.",
            "<strong>Parentheses &amp; fraction models:</strong> Shows <code>5(x + 2) = 35</code> as 5 identical <code>[x | 2]</code> groups (comparing Road A vs. Road B) and visually doubles two <code>½x</code> halves to undo a fractional coefficient.",
            "<strong>Full portal coverage + tutor prompts:</strong> Preserves all core Lesson 14 problems (<code>2x + 9 = 25</code>, <code>3(x + 4) = 27</code>, <code>½x + 7 = 3</code>, <code>4x + 9 = 33</code>, and error analysis on <code>−4(x + 5) = 28</code>) with built-in <em>Talk It Out</em> prompts."
        ],
    },
    {
        "slug": "answer-key",
        "tab_short": "Tutor Answer Key",
        "tab_meta": "All 3 · 1 p",
        "title": "Tutor Quick Answer Key (All 3 Lessons)",
        "eureka": "Eureka Math G7 Modules 1–3 · Tutor Companion",
        "source_file": "00-tutor-answer-keys.html",
        "pdf_file": "pdfs/00-tutor-answer-keys.pdf",
        "source_origin": "1-Page Session Reference",
        "pages": ["1 · Complete Answer Key"],
        "notes": [
            "<strong>Single-page session companion:</strong> Every problem, verification check, and <em>Spot the Mistake!</em> explanation across all three lessons fits cleanly on one printable US Letter sheet."
        ],
    },
]


def extract_sheet_pages(filepath: Path, prefix: str) -> str:
    html = filepath.read_text(encoding="utf-8")
    articles = re.findall(r"<article class=\"sheet-page\"[\s\S]*?</article>", html)
    if not articles:
        raise ValueError(f"No .sheet-page articles found in {filepath}")

    # Scope any SVG internal IDs so markers and <use> symbols never collide across tabs
    scoped_pages = []
    for idx, art in enumerate(articles, start=1):
        ids = set(re.findall(r'\bid="([^"]+)"', art))
        scoped = art
        for orig_id in ids:
            new_id = f"{prefix}-{orig_id}"
            scoped = scoped.replace(f'id="{orig_id}"', f'id="{new_id}"')
            scoped = scoped.replace(f"url(#{orig_id})", f"url(#{new_id})")
            scoped = scoped.replace(f'href="#{orig_id}"', f'href="#{new_id}"')
        # Add page anchor ID for jump pills
        scoped = scoped.replace(
            '<article class="sheet-page"',
            f'<article class="sheet-page" id="{prefix}-p{idx}"',
            1,
        )
        scoped_pages.append(scoped)

    return "\n\n".join(scoped_pages)


def build_html() -> str:
    tab_buttons = []
    tab_panels = []

    for i, lesson in enumerate(LESSONS):
        is_first = i == 0
        slug = lesson["slug"]
        selected_attr = 'aria-selected="true" focusgroupstart tabindex="0"' if is_first else 'aria-selected="false" tabindex="-1"'
        tab_buttons.append(
            f'          <button type="button" role="tab" class="app-tab" id="tab-{slug}" '
            f'data-slug="{slug}" data-pdf="{lesson["pdf_file"]}" {selected_attr}>'
            f'<span class="tab-label">{lesson["tab_short"]}</span>'
            f'<span class="tab-meta">{lesson["tab_meta"]}</span>'
            f"</button>"
        )

        pages_html = extract_sheet_pages(ROOT / lesson["source_file"], slug)
        notes_li = "\n".join(f"                <li>{note}</li>" for note in lesson["notes"])
        page_pills = "\n".join(
            f'                <a class="jump-pill" href="#{slug}-p{p_idx}">{p_label}</a>'
            for p_idx, p_label in enumerate(lesson["pages"], start=1)
        )

        hidden_attr = ' tabindex="0"' if is_first else ' hidden="until-found"'
        tab_panels.append(
            f'''      <div class="tab-panel" role="tabpanel" id="panel-{slug}" aria-labelledby="tab-{slug}" data-slug="{slug}"{hidden_attr}>
        <div class="panel-inner">
          <div class="lesson-context-bar no-print">
            <div class="context-top">
              <div class="context-titles">
                <span class="context-kicker">{lesson["eureka"]} · {lesson["source_origin"]}</span>
                <h2 class="context-heading">{lesson["title"]}</h2>
              </div>
              <div class="context-links">
                <a class="ctx-btn" href="{lesson["pdf_file"]}" target="_blank" rel="noopener">Open PDF ↗</a>
              </div>
            </div>

            <div class="context-bottom">
              <details class="redesign-notes">
                <summary>What changed &amp; why (Eureka alignment notes)</summary>
                <ul>
{notes_li}
                </ul>
              </details>
              <nav class="page-jumps" aria-label="Jump to page in {lesson["title"]}">
                <span class="jump-label">Pages:</span>
{page_pills}
              </nav>
            </div>
          </div>

          <div class="sheets-stage">
            <div class="sheets-stack">
{pages_html}
            </div>
          </div>
        </div>
      </div>'''
        )

    tabs_markup = "\n".join(tab_buttons)
    panels_markup = "\n\n".join(tab_panels)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Step Up Tutoring · Eureka-Aligned Grade 7 Worksheet Redesign</title>
  <meta name="description" content="Three redesigned, intuitive, Eureka Math-aligned Grade 7 worksheets for Step Up Tutoring with printable PDFs and a tutor quick answer key.">
  <link rel="stylesheet" href="worksheet-system.css">
  <style>
    /* =========================================================
     * UNIFIED TEAM VIEWER SHELL (Built over worksheet-system.css)
     * ========================================================= */
    body {{
      padding: 0;
      gap: 0;
      background: #dce8e4;
      display: block;
      min-block-size: 100dvb;
    }}

    .app-topbar {{
      position: sticky;
      inset-block-start: 0;
      z-index: 40;
      background: rgba(255, 255, 255, 0.96);
      backdrop-filter: blur(10px);
      border-block-end: 1.5px solid var(--soft-border);
      box-shadow: 0 4px 16px rgba(22, 54, 56, 0.06);
    }}

    .topbar-inner {{
      max-inline-size: 1220px;
      margin-inline: auto;
      padding-block: 10px 0;
      padding-inline: 20px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}

    .topbar-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
    }}

    .app-brand {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .brand-mark {{
      inline-size: 32px;
      block-size: 32px;
      border-radius: 9px;
      background: var(--sage);
      color: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 0.9rem;
      flex-shrink: 0;
    }}

    .brand-text {{
      display: flex;
      flex-direction: column;
      line-height: 1.15;
    }}

    .brand-title {{
      margin: 0;
      font-family: var(--font-display);
      font-size: 0.98rem;
      font-weight: 800;
      color: var(--ink);
    }}

    .brand-title span {{
      color: var(--coral);
    }}

    .brand-sub {{
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--ink-muted);
    }}

    .topbar-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}

    .tool-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding-block: 7px;
      padding-inline: 12px;
      border-radius: var(--radius-pill);
      border: 1.5px solid var(--soft-border);
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-display);
      font-size: 0.78rem;
      font-weight: 800;
      cursor: pointer;
      text-decoration: none;
      white-space: nowrap;
      transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }}

    .tool-btn:hover {{
      border-color: var(--sage);
      background: var(--sage-bg);
    }}

    .tool-btn:focus-visible {{
      outline: 2.5px solid var(--coral);
      outline-offset: 2px;
    }}

    .tool-btn.primary {{
      background: var(--sage);
      border-color: var(--sage);
      color: #ffffff;
    }}

    .tool-btn.primary:hover {{
      background: var(--sage-dark);
      border-color: var(--sage-dark);
    }}

    .tool-btn[aria-pressed="true"] {{
      background: var(--coral-bg);
      border-color: var(--coral);
      color: var(--coral-dark);
    }}

    /* Single-row accessible tablist (Modern Web Guidance) */
    .tablist-scroll {{
      display: flex;
      align-items: stretch;
      gap: 4px;
      overflow-x: auto;
      scrollbar-width: none;
      scroll-snap-type: inline proximity;
      margin-inline: -4px;
      padding-inline: 4px;
    }}

    .tablist-scroll::-webkit-scrollbar {{
      display: none;
    }}

    .app-tab {{
      position: relative;
      flex: none;
      scroll-snap-align: start;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding-block: 10px 11px;
      padding-inline: 14px;
      border: none;
      background: transparent;
      font-family: var(--font-display);
      font-size: 0.85rem;
      font-weight: 800;
      color: var(--ink-muted);
      cursor: pointer;
      white-space: nowrap;
    }}

    .app-tab:hover {{
      color: var(--ink);
    }}

    .app-tab:focus-visible {{
      outline: 2.5px solid var(--coral);
      outline-offset: -3px;
      border-radius: 8px;
    }}

    .tab-meta {{
      font-size: 0.68rem;
      font-weight: 800;
      padding-block: 2px;
      padding-inline: 7px;
      border-radius: var(--radius-pill);
      background: var(--page-bg);
      border: 1px solid var(--soft-border);
      color: var(--ink-muted);
    }}

    .app-tab[aria-selected="true"] {{
      color: var(--sage-dark);
    }}

    .app-tab[aria-selected="true"] .tab-meta {{
      background: var(--sage-bg);
      border-color: var(--sage-border);
      color: var(--sage-dark);
    }}

    /* Non-color indicator per WCAG 1.4.1 & Modern Web Guidance */
    .app-tab[aria-selected="true"]::after {{
      content: "";
      position: absolute;
      inset: auto 8px 0;
      border-block-end: 3.5px solid var(--coral);
      border-radius: 3px 3px 0 0;
    }}

    /* Tab Panels Grid — avoids empty strip artifacts with hidden="until-found" */
    .panels-host {{
      display: grid;
      grid-template-columns: minmax(0, 1fr);
    }}

    .tab-panel {{
      grid-area: 1 / 1;
      min-inline-size: 0;
    }}

    .panel-inner {{
      max-inline-size: 1000px;
      margin-inline: auto;
      padding-block: 20px 56px;
      padding-inline: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 20px;
    }}

    /* Lesson Context & Collapsible Redesign Notes */
    .lesson-context-bar {{
      inline-size: min(8.5in, 100%);
      background: var(--surface);
      border: 1.5px solid var(--sage-border);
      border-radius: var(--radius-lg);
      padding-block: 14px;
      padding-inline: 18px;
      box-shadow: 0 4px 14px rgba(22, 54, 56, 0.06);
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}

    .context-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .context-kicker {{
      display: block;
      font-size: 0.72rem;
      font-weight: 800;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      color: var(--sage-dark);
    }}

    .context-heading {{
      margin: 2px 0 0;
      font-family: var(--font-display);
      font-size: 1.08rem;
      font-weight: 800;
      color: var(--ink);
    }}

    .context-links {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .ctx-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding-block: 6px;
      padding-inline: 12px;
      border-radius: var(--radius-pill);
      border: 1.5px solid var(--card-border);
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-display);
      font-size: 0.78rem;
      font-weight: 800;
      text-decoration: none;
    }}

    .ctx-btn:hover {{
      background: var(--page-bg);
    }}

    .ctx-btn.primary {{
      background: var(--coral);
      border-color: var(--coral);
      color: #ffffff;
    }}

    .ctx-btn.primary:hover {{
      background: var(--coral-dark);
      border-color: var(--coral-dark);
    }}

    .context-bottom {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      padding-block-start: 8px;
      border-block-start: 1px solid var(--soft-border);
    }}

    .redesign-notes {{
      flex: 1 1 320px;
      font-size: 0.84rem;
      color: var(--ink);
    }}

    .redesign-notes summary {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 0.82rem;
      color: var(--sage-dark);
      cursor: pointer;
      user-select: none;
    }}

    .redesign-notes ul {{
      margin: 8px 0 2px;
      padding-inline-start: 18px;
      display: flex;
      flex-direction: column;
      gap: 5px;
      line-height: 1.45;
    }}

    .redesign-notes code {{
      background: var(--sage-bg);
      padding: 1px 5px;
      border-radius: 4px;
      font-size: 0.88em;
      font-weight: 800;
      color: var(--sage-dark);
    }}

    .page-jumps {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 6px;
    }}

    .jump-label {{
      font-size: 0.74rem;
      font-weight: 800;
      color: var(--ink-muted);
    }}

    .jump-pill {{
      font-size: 0.74rem;
      font-weight: 800;
      color: var(--ink);
      background: var(--page-bg);
      border: 1px solid var(--soft-border);
      padding-block: 3px;
      padding-inline: 9px;
      border-radius: var(--radius-pill);
      text-decoration: none;
    }}

    .jump-pill:hover {{
      border-color: var(--sage);
      background: var(--sage-bg);
      color: var(--sage-dark);
    }}

    /* Worksheet Stage — responsive scaling on small screens, full 8.5in × 11in on desktop */
    .sheets-stage {{
      inline-size: 100%;
      display: flex;
      justify-content: center;
    }}

    .sheets-stack {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 26px;
      transform-origin: top center;
    }}

    .sheet-page {{
      scroll-margin-top: 120px;
    }}

    /* Optional Try-Typing interactive mode */
    body.interactive-mode .ans-box,
    body.interactive-mode .ans-line {{
      cursor: text;
      outline: none;
      font-family: var(--font-display);
      font-weight: 800;
      color: var(--sage-dark);
      text-align: center;
      background: #ffffff;
      box-shadow: 0 0 0 2px rgba(31, 122, 86, 0.14);
    }}

    body.interactive-mode .ans-box:focus,
    body.interactive-mode .ans-line:focus {{
      border-color: var(--sage);
      border-style: solid;
      box-shadow: 0 0 0 3px rgba(31, 122, 86, 0.25);
    }}

    body.interactive-mode .choice-circle,
    body.interactive-mode .choice-pill,
    body.interactive-mode .check-option {{
      cursor: pointer;
      user-select: none;
    }}

    body.interactive-mode .choice-circle.picked,
    body.interactive-mode .choice-pill.picked {{
      background: var(--sage);
      border-color: var(--sage);
      color: #ffffff;
    }}

    body.interactive-mode .check-option.picked .check-box {{
      background: var(--sage);
      box-shadow: inset 0 0 0 3px #ffffff;
    }}

    .live-toast {{
      position: fixed;
      inset-block-end: 20px;
      inset-inline-end: 20px;
      z-index: 60;
      background: var(--ink);
      color: #ffffff;
      padding-block: 10px;
      padding-inline: 16px;
      border-radius: var(--radius-pill);
      font-family: var(--font-display);
      font-size: 0.82rem;
      font-weight: 800;
      box-shadow: 0 8px 24px rgba(22, 54, 56, 0.25);
      opacity: 0;
      transform: translateY(8px);
      pointer-events: none;
      transition: opacity 0.2s ease, transform 0.2s ease;
    }}

    .live-toast.show {{
      opacity: 1;
      transform: translateY(0);
    }}

    /* Clean printing: print ONLY the currently active worksheet! */
    @media print {{
      .no-print,
      .app-topbar,
      .live-toast,
      .tab-panel[hidden] {{
        display: none !important;
      }}

      body {{
        background: none !important;
      }}

      .panel-inner {{
        padding: 0 !important;
        max-inline-size: none !important;
        gap: 0 !important;
      }}

      .sheets-stage,
      .sheets-stack {{
        display: block !important;
        transform: none !important;
        zoom: 1 !important;
        block-size: auto !important;
      }}
    }}
  </style>
</head>
<body>

  <header class="app-topbar no-print">
    <div class="topbar-inner">
      <div class="topbar-row">
        <div class="app-brand">
          <span class="brand-mark" aria-hidden="true">SU</span>
          <div class="brand-text">
            <h1 class="brand-title">Step Up Tutoring · <span>Eureka Worksheet Redesign</span></h1>
            <span class="brand-sub">Grade 7 Modules 1–3 · Visual Intuition First · Print &amp; Whiteboard Ready</span>
          </div>
        </div>

        <div class="topbar-actions">
          <button type="button" class="tool-btn" id="btn-interactive" aria-pressed="false">
            <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>
            Try Fillable Mode
          </button>
          <button type="button" class="tool-btn" id="btn-copy-link">
            <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
            Copy Share Link
          </button>
          <button type="button" class="tool-btn" id="btn-print">
            <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg>
            Print Lesson
          </button>
          <a class="tool-btn primary" id="btn-download-pdf" href="pdfs/01-constant-of-proportionality.pdf" download>
            <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
            Download PDF
          </a>
        </div>
      </div>

      <div class="tablist-scroll" role="tablist" focusgroup="tablist nomemory" aria-label="Grade 7 Eureka Math Worksheets">
{tabs_markup}
      </div>
    </div>
  </header>

  <main class="panels-host" id="main-content">
{panels_markup}
  </main>

  <div class="live-toast" id="live-toast" role="status" aria-live="polite"></div>

  <script>
    (() => {{
      const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
      const panels = Array.from(document.querySelectorAll('[role="tabpanel"]'));
      const downloadBtn = document.getElementById('btn-download-pdf');
      const printBtn = document.getElementById('btn-print');
      const copyBtn = document.getElementById('btn-copy-link');
      const interactiveBtn = document.getElementById('btn-interactive');
      const toast = document.getElementById('live-toast');
      let toastTimer = null;

      function showToast(msg) {{
        toast.textContent = msg;
        toast.classList.add('show');
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => toast.classList.remove('show'), 2400);
      }}

      function selectTab(targetTab, {{ updateHash = true, scrollTop = false }} = {{}}) {{
        const slug = targetTab.dataset.slug;
        for (const tab of tabs) {{
          const active = tab === targetTab;
          tab.setAttribute('aria-selected', String(active));
          tab.tabIndex = active ? 0 : -1;
          tab.toggleAttribute('focusgroupstart', active);
        }}

        for (const panel of panels) {{
          const active = panel.dataset.slug === slug;
          if (active) {{
            panel.removeAttribute('hidden');
            panel.tabIndex = 0;
          }} else {{
            panel.setAttribute('hidden', 'until-found');
            panel.removeAttribute('tabindex');
          }}
        }}

        downloadBtn.href = targetTab.dataset.pdf;
        targetTab.scrollIntoView({{ block: 'nearest', inline: 'nearest' }});

        if (updateHash && location.hash !== `#${{slug}}`) {{
          history.replaceState(null, '', `#${{slug}}`);
        }}
        if (scrollTop) {{
          window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}
        scaleSheets();
      }}

      // Click & full keyboard tablist navigation (roving tabindex fallback across all browsers)
      tabs.forEach((tab, index) => {{
        tab.addEventListener('click', () => selectTab(tab, {{ scrollTop: true }}));
        tab.addEventListener('keydown', (e) => {{
          let nextIdx = null;
          if (e.key === 'ArrowRight') nextIdx = (index + 1) % tabs.length;
          else if (e.key === 'ArrowLeft') nextIdx = (index - 1 + tabs.length) % tabs.length;
          else if (e.key === 'Home') nextIdx = 0;
          else if (e.key === 'End') nextIdx = tabs.length - 1;
          if (nextIdx !== null) {{
            e.preventDefault();
            tabs[nextIdx].focus();
            selectTab(tabs[nextIdx]);
          }}
        }});
      }});

      // Sync tab when browser Find-in-Page matches inside hidden="until-found" panel
      panels.forEach((panel) => {{
        panel.addEventListener('beforematch', () => {{
          const tab = tabs.find((t) => t.dataset.slug === panel.dataset.slug);
          if (tab) selectTab(tab);
        }});
      }});

      // Deep link support (#proportionality, #rational-numbers, #two-step-equations, #answer-key)
      function syncFromHash() {{
        const raw = location.hash.replace(/^#/, '');
        if (!raw) return;
        const matchedTab = tabs.find((t) => raw === t.dataset.slug || raw.startsWith(`${{t.dataset.slug}}-p`));
        if (matchedTab) {{
          selectTab(matchedTab, {{ updateHash: false }});
          if (raw.includes('-p')) {{
            const pageEl = document.getElementById(raw);
            if (pageEl) pageEl.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
          }}
        }}
      }}
      window.addEventListener('hashchange', syncFromHash);
      syncFromHash();

      // Print active lesson
      printBtn.addEventListener('click', () => window.print());

      // Copy shareable link
      copyBtn.addEventListener('click', async () => {{
        const url = location.href;
        try {{
          await navigator.clipboard.writeText(url);
          showToast('Share link copied to clipboard!');
        }} catch {{
          showToast('Copy the URL from your address bar to share.');
        }}
      }});

      // Optional interactive fillable test-drive mode
      let interactiveOn = false;
      function toggleInteractive() {{
        interactiveOn = !interactiveOn;
        document.body.classList.toggle('interactive-mode', interactiveOn);
        interactiveBtn.setAttribute('aria-pressed', String(interactiveOn));
        interactiveBtn.lastChild.textContent = interactiveOn ? ' Fillable Mode: On' : ' Try Fillable Mode';

        document.querySelectorAll('.ans-box, .ans-line').forEach((el) => {{
          if (interactiveOn) {{
            el.setAttribute('contenteditable', 'true');
            el.setAttribute('spellcheck', 'false');
          }} else {{
            el.removeAttribute('contenteditable');
          }}
        }});
        showToast(interactiveOn ? 'Fillable mode on — click any orange box or choice!' : 'Fillable mode off.');
      }}
      interactiveBtn.addEventListener('click', toggleInteractive);

      document.addEventListener('click', (e) => {{
        if (!interactiveOn) return;
        const choice = e.target.closest('.choice-circle, .choice-pill, .check-option');
        if (choice) choice.classList.toggle('picked');
      }});

      // Responsive sheet fit on tablets & phones without breaking 8.5in × 11in layout
      function scaleSheets() {{
        const sheetPx = 816; // 8.5in at 96dpi
        const available = Math.max(300, window.innerWidth - 32);
        const scale = available < sheetPx ? available / sheetPx : 1;
        document.querySelectorAll('.sheets-stack').forEach((stack) => {{
          if (scale < 1) {{
            stack.style.zoom = String(scale);
          }} else {{
            stack.style.zoom = '';
          }}
        }});
      }}
      window.addEventListener('resize', scaleSheets);
      scaleSheets();
    }})();
  </script>
</body>
</html>
'''


if __name__ == "__main__":
    out = ROOT / "index.html"
    out.write_text(build_html(), encoding="utf-8")
    print(f"Generated {out} ({out.stat().st_size:,} bytes)")
