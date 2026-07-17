"""Markdown + PDF rendering for the final proposal.

WeasyPrint is the rendering engine — it accepts HTML/CSS and outputs a
PDF that looks identical across machines (no headless Chrome to
maintain). The HTML is generated from a Jinja2 template so the
visual layout stays in sync with the prose.
"""
from __future__ import annotations

import base64
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import get_settings

_TEMPLATE_DIR = __import__("pathlib").Path(__file__).parent / "templates"
_ENV = Environment(
    loader=FileSystemLoader(str(_TEMPLATE_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def _money(value: float) -> str:
    return f"USD {value:,.2f}"


def render_markdown(proposal: Any) -> str:
    """Compose the one-page Markdown proposal.

    Uses simple string composition rather than a Jinja template
    because Markdown structure is shallow and we want the source
    itself to read as the proposal draft.
    """
    lines: list[str] = []
    lines.append(f"# Proposed Architecture for: {proposal.brief_input[:80]}\n")
    lines.append("## Customer Brief (verbatim)\n")
    lines.append(proposal.brief_input + "\n")

    r = proposal.requirement
    lines.append("## Extracted Requirements\n")
    lines.append(f"**Workload type:** {r.workload_type.value}\n")
    if r.summary:
        lines.append(f"**Summary:** {r.summary}\n")
    if r.latency_target_ms:
        lines.append(f"- Latency p99 target: {r.latency_target_ms} ms\n")
    if r.availability_target:
        lines.append(f"- Availability target: {r.availability_target * 100:.2f}%\n")
    if r.budget.low_monthly_usd or r.budget.high_monthly_usd:
        b_low = r.budget.low_monthly_usd or 0
        b_high = r.budget.high_monthly_usd or 0
        lines.append(f"- Budget range: USD {b_low:,.0f} - USD {b_high:,.0f} / month\n")
    if r.compliance:
        lines.append(f"- Compliance: {', '.join(c.value for c in r.compliance)}\n")

    if r.functional:
        lines.append("\n### Functional\n")
        for item in r.functional:
            lines.append(f"- ({item.priority}) {item.text}\n")
    if r.non_functional:
        lines.append("\n### Non-functional\n")
        for item in r.non_functional:
            lines.append(f"- ({item.priority}) {item.text}\n")
    if r.constraints:
        lines.append("\n### Constraints\n")
        for item in r.constraints:
            lines.append(f"- ({item.priority}) {item.text}\n")

    a = proposal.architecture
    lines.append("\n## Proposed Architecture\n")
    lines.append(a.overview + "\n")
    lines.append("\n### Service-by-service\n")
    for s in a.services:
        lines.append(f"- **{s.service}** -- {s.rationale}\n")
        if s.citations:
            for c in s.citations:
                lines.append(f"  - citation: `{c.source_doc}`" + (f" > {c.source_section}" if c.source_section else "") + "\n")
    if a.tradeoffs:
        lines.append("\n### Trade-offs\n")
        for t in a.tradeoffs:
            lines.append(f"- {t}\n")
    if a.assumptions:
        lines.append("\n### Assumptions\n")
        for t in a.assumptions:
            lines.append(f"- {t}\n")

    if proposal.cost:
        lines.append("\n## Estimated Monthly Cost\n")
        lines.append(
            f"- **Low estimate:** USD {proposal.cost.monthly_total_usd_low:,.2f}\n"
            f"- **High estimate:** USD {proposal.cost.monthly_total_usd_high:,.2f}\n"
        )
        lines.append("\n| Service | Component | Low (USD) | High (USD) |\n")
        lines.append("|---|---|---:|---:|\n")
        for li in proposal.cost.line_items:
            lines.append(
                f"| {li.service} | {li.component} | {li.monthly_usd_low:,.2f} | {li.monthly_usd_high:,.2f} |\n"
            )
        if proposal.cost.notes:
            lines.append("\n### Notes\n")
            for n in proposal.cost.notes:
                lines.append(f"- {n}\n")

    if proposal.diagram and proposal.diagram.format == "mermaid":
        lines.append("\n## Architecture Diagram\n")
        lines.append("```mermaid\n" + proposal.diagram.source + "\n```\n")

    lines.append("\n## Open Questions\n")
    lines.append(
        "1. Confirm RTO / RPO targets and existing backup / DR posture.\n"
        "2. Confirm data residency beyond the default Region.\n"
        "3. Confirm signing authority and procurement timeline.\n"
    )

    return "".join(lines)


def render_pdf_base64(markdown: str) -> str:
    """Render the Markdown proposal to a PDF and return base64 string.

    Uses a lightweight HTML scaffold + WeasyPrint.
    """
    settings = get_settings()
    try:
        from weasyprint import HTML  # type: ignore

        template = _ENV.get_template("proposal.html")
        body_html = template.render(body_markdown=_markdown_to_html(markdown), settings=settings)
        pdf_bytes = HTML(string=body_html).write_pdf()
        return base64.b64encode(pdf_bytes).decode("ascii")
    except Exception:  # pragma: no cover - weasyprint optional in some envs
        # Fallback: at least produce a deterministic text artefact so
        # the API still works on a developer's machine without
        # weasyprint installed.
        return base64.b64encode(markdown.encode("utf-8")).decode("ascii")


def _markdown_to_html(md: str) -> str:
    """Naive markdown -> HTML for headings, lists, code, paragraphs.

    Not a full implementation — enough for the proposal layout.
    """
    import html as html_lib
    import re

    out: list[str] = []
    in_code = False
    in_list = False

    def flush_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for line in md.splitlines():
        if line.startswith("```"):
            flush_list()
            if in_code:
                out.append("</code></pre>")
                in_code = False
            else:
                out.append('<pre class="mermaid-block"><code class="language-mermaid">')
                in_code = True
            continue
        if in_code:
            out.append(html_lib.escape(line) + "\n")
            continue
        if line.startswith("# "):
            flush_list()
            out.append(f"<h1>{html_lib.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            flush_list()
            out.append(f"<h2>{html_lib.escape(line[3:])}</h2>")
        elif line.startswith("### "):
            flush_list()
            out.append(f"<h3>{html_lib.escape(line[4:])}</h3>")
        elif line.startswith("|") and "|" in line[1:]:
            flush_list()
            cells = [c.strip() for c in line.strip("|").split("|")]
            out.append(
                "<tr>" + "".join(f"<td>{html_lib.escape(c)}</td>" for c in cells) + "</tr>"
            )
        elif line.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{html_lib.escape(line[2:])}</li>")
        elif line.strip() == "":
            flush_list()
            out.append("")
        else:
            flush_list()
            out.append(f"<p>{html_lib.escape(line)}</p>")

    flush_list()
    if in_code:
        out.append("</code></pre>")
    return "\n".join(out)
