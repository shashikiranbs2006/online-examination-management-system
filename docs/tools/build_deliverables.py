"""Build the OEMS report PDF and editable PPTX from the checked-in doc pack.

Uses PyMuPDF and Python's standard library only. Run from the repository root:
    python docs/tools/build_deliverables.py
"""
from __future__ import annotations

import html
import re
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import fitz

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
REPORT_MD = DOCS / "OEMS-35-final-report.md"
PDF_OUT = DOCS / "OEMS-35-final-report.pdf"
PPTX_OUT = DOCS / "OEMS-36-presentation.pptx"

NAVY = "142D4E"
TEAL = "147D86"
MUTED = "53687D"
PALE = "F4F7FB"
LINE = "D6E0EA"
WHITE = "FFFFFF"
ORANGE = "C17B35"
EMU = 9525


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def markdown_body(source: str) -> str:
    """Convert the small, controlled Markdown subset used in the report."""
    lines = source.splitlines()
    out: list[str] = []
    i = 0
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i].strip()
        if not line:
            close_lists()
            i += 1
            continue
        if line == "---":
            close_lists()
            out.append('<hr class="rule">')
            i += 1
            continue
        if line.startswith("|"):
            close_lists()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(raw)
                i += 1
            rows = [r for r in rows if not all(re.fullmatch(r":?-{3,}:?", c or "-") for c in r)]
            out.append("<table>")
            for ri, row in enumerate(rows):
                tag = "th" if ri == 0 else "td"
                out.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in row) + "</tr>")
            out.append("</table>")
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            close_lists()
            level = len(m.group(1))
            heading = inline(m.group(2))
            pagebreak = ' class="pagebreak"' if heading.startswith("Appendix A.") else ""
            out.append(f"<h{level}{pagebreak}>{heading}</h{level}>")
            i += 1
            continue
        if line.startswith("- "):
            if in_ol:
                close_lists()
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline(line[2:])}</li>")
            i += 1
            continue
        if re.match(r"^\d+\.\s", line):
            if in_ul:
                close_lists()
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline(re.sub(r'^\d+\.\s+', '', line))}</li>")
            i += 1
            continue
        close_lists()
        out.append(f"<p>{inline(line)}</p>")
        i += 1
    close_lists()
    return "\n".join(out)


def build_pdf() -> None:
    source = REPORT_MD.read_text(encoding="utf-8")
    body = markdown_body(source)
    css = r"""
    * { font-family: Arial, sans-serif; }
    body { color: #263b50; font-size: 9.4pt; line-height: 1.36; }
    h1 { color: #142d4e; font-size: 22pt; margin: 0 0 8pt; }
    h2 { color: #142d4e; font-size: 14pt; margin: 15pt 0 5pt; border-bottom: 1px solid #d6e0ea; padding-bottom: 3pt; }
    h2.pagebreak { page-break-before: always; }
    h3 { color: #147d86; font-size: 10.5pt; margin: 9pt 0 3pt; }
    p { margin: 0 0 5.5pt; }
    ul, ol { margin: 2pt 0 7pt 17pt; padding-left: 10pt; }
    li { margin: 0 0 3pt; }
    table { border-collapse: collapse; width: 100%; margin: 5pt 0 9pt; font-size: 7.2pt; line-height: 1.22; }
    th { background: #142d4e; color: white; font-weight: bold; text-align: left; }
    th, td { border: 0.5pt solid #d6e0ea; padding: 4pt 4.5pt; vertical-align: top; }
    tr:nth-child(even) td { background: #f4f7fb; }
    code { font-family: Courier New, monospace; font-size: 8.3pt; color: #145d67; }
    a { color: #147d86; text-decoration: underline; }
    .cover { height: 700pt; padding-top: 135pt; }
    .eyebrow { font-size: 11pt; font-weight: bold; letter-spacing: 2pt; color: #147d86; }
    .cover h1 { font-size: 34pt; line-height: 1.1; margin-top: 30pt; }
    .cover h2 { border: 0; font-size: 21pt; color: #53687d; font-weight: normal; margin-top: 5pt; }
    .meta { margin-top: 45pt; padding-top: 12pt; border-top: 2pt solid #147d86; font-size: 11pt; line-height: 1.7; }
    .rule { border: 0; border-top: 1pt solid #d6e0ea; margin: 12pt 0; }
    """
    cover_html = f"""<!doctype html><html><head><meta charset="utf-8"></head><body>
    <section class="cover"><div class="eyebrow">ONLINE EXAMINATION MANAGEMENT SYSTEM</div>
    <h1>Project scope,<br>delivery and review</h1>
    <h2>Requirements through demonstration</h2>
    <div class="meta"><b>Prepared:</b> 10 December 2026<br>
    <b>Application baseline:</b> main at d6a3618<br>
    <b>Jira Sprint 1:</b> 6–20 December 2026<br>
    <b>Task schedule:</b> relative dependency windows<br>
    <b>Evidence:</b> screenshots pending genuine capture</div></section></body></html>"""
    body_html = f"<!doctype html><html><head><meta charset=\"utf-8\"></head><body>{body}</body></html>"
    layout_pdf = Path(tempfile.gettempdir()) / "OEMS-35-layout-temp.pdf"
    writer = fitz.DocumentWriter(str(layout_pdf))
    page_rect = fitz.Rect(0, 0, 595.28, 841.89)
    content_rect = fitz.Rect(48, 48, 547, 794)
    cover_story = fitz.Story(cover_html, user_css=css)
    cover_device = writer.begin_page(page_rect)
    cover_story.place(content_rect)
    cover_story.draw(cover_device)
    writer.end_page()
    story = fitz.Story(body_html, user_css=css)
    page_count = 1
    while True:
        device = writer.begin_page(page_rect)
        more, _filled = story.place(content_rect)
        story.draw(device)
        writer.end_page()
        page_count += 1
        if not more:
            break
        if page_count > 35:
            raise RuntimeError("Report layout exceeded 35 pages; check flow content.")
    writer.close()
    doc = fitz.open(layout_pdf)
    # Add restrained running furniture after layout so it never collides with flowed content.
    for ix, page in enumerate(doc, start=1):
        # The flow engine can leave empty table-cell fills below the final paragraph on a page.
        # Clear only the unused lower body area, preserving all text and the footer.
        if 1 < ix <= len(doc) - 2:
            text_bottom = max((word[3] for word in page.get_text("words") if word[1] < 800), default=180)
            if text_bottom < 780:
                page.draw_rect(fitz.Rect(48, text_bottom + 8, 547, 798), color=(1, 1, 1), fill=(1, 1, 1), overlay=True)
        if ix > 1:
            page.draw_line(fitz.Point(48, 30), fitz.Point(547, 30), color=(0.82, 0.87, 0.91), width=0.7)
            page.insert_text((48, 23), "OEMS | PROJECT DOCUMENTATION", fontsize=7.5, fontname="hebo", color=(0.08, 0.18, 0.31))
        page.draw_line(fitz.Point(48, 811), fitz.Point(547, 811), color=(0.82, 0.87, 0.91), width=0.7)
        page.insert_text((48, 827), "Source baseline: repository main at d6a3618 | Planning windows are relative", fontsize=7, fontname="helv", color=(0.33, 0.41, 0.49))
        page.insert_text((521, 827), f"{ix}", fontsize=8, fontname="hebo", color=(0.08, 0.18, 0.31))
    # Include the actual process and timeline diagrams as vector appendix pages.
    for filename, heading in [
        ("OEMS-12-scrum-process.svg", "Appendix B | OEMS-12 Scrum process model"),
        ("OEMS-14-relative-gantt.svg", "Appendix C | OEMS-14 relative Gantt timeline"),
    ]:
        svg_bytes = (DOCS / filename).read_bytes()
        svg_doc = fitz.open(stream=svg_bytes, filetype="svg")
        vector_pdf = fitz.open(stream=svg_doc.convert_to_pdf(), filetype="pdf")
        page = doc.new_page(width=842, height=595)
        page.insert_text((28, 34), heading, fontsize=16, fontname="hebo", color=(0.08, 0.18, 0.31))
        page.show_pdf_page(fitz.Rect(24, 52, 818, 570), vector_pdf, 0, keep_proportion=True)
        page.insert_text((28, 586), "Jira Sprint 1: 6-20 Dec 2026; task-level bars remain relative.", fontsize=8, fontname="helv", color=(0.33, 0.41, 0.49))
        svg_doc.close()
        vector_pdf.close()
    doc.set_metadata({"title": "OEMS Full Project Scope, Delivery and Review Report", "author": "OEMS Project Documentation", "subject": "Full Jira project lifecycle; assigned OEMS documentation deliverables included"})
    doc.save(PDF_OUT, garbage=4, deflate=True)
    doc.close()
    try:
        layout_pdf.unlink(missing_ok=True)
    except PermissionError:
        pass


def x(px: float) -> str:
    return str(round(px * EMU))


def esc(text: str) -> str:
    return escape(text, {'"': '&quot;'})


class Slide:
    def __init__(self, title: str, source: str, kicker: str = "OEMS PROJECT DOCUMENTATION"):
        self.items: list[str] = []
        self.next_id = 2
        self.rect(0, 0, 1280, 720, PALE, line=PALE)
        self.text(64, 28, 850, 26, kicker, 10, TEAL, bold=True, tracking=120)
        self.text(64, 62, 1140, 72, title, 30, NAVY, bold=True)
        self.line(64, 137, 1152, 0, LINE, 1)
        self.line(64, 678, 1152, 0, LINE, 1)
        self.text(64, 686, 1030, 18, source, 8, MUTED)
        self.text(1170, 684, 42, 22, "", 9, MUTED, align="r")

    def shape(self, xml: str) -> None:
        self.items.append(xml)

    def rect(self, left: float, top: float, width: float, height: float, fill: str, line: str | None = None, radius: bool = False, sid: int | None = None) -> int:
        sid = sid or self._id()
        geom = "roundRect" if radius else "rect"
        ln = f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>' if line else '<a:ln><a:noFill/></a:ln>'
        self.shape(f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Shape {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x(left)}" y="{x(top)}"/><a:ext cx="{x(width)}" cy="{x(height)}"/></a:xfrm><a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>{ln}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>')
        return sid

    def text(self, left: float, top: float, width: float, height: float, text: str, size: float = 18, color: str = NAVY, bold: bool = False, align: str = "l", valign: str = "ctr", sid: int | None = None, italic: bool = False, tracking: int = 0) -> int:
        sid = sid or self._id()
        paragraphs = text.split("\n")
        body = []
        for line in paragraphs:
            ppr = f'<a:pPr algn="{align}" marL="0" indent="0"/>'
            b = ' b="1"' if bold else ''
            it = ' i="1"' if italic else ''
            spc = f'<a:spcPct val="{tracking}"/>' if tracking else ''
            body.append(f'<a:p>{ppr}<a:r><a:rPr lang="en-US" sz="{round(size*100)}"{b}{it}><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Arial"/>{spc}</a:rPr><a:t xml:space="preserve">{esc(line)}</a:t></a:r><a:endParaRPr lang="en-US" sz="{round(size*100)}"/></a:p>')
        sid_name = f'Text {sid}'
        tx = ''.join(body)
        self.shape(f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{sid_name}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x(left)}" y="{x(top)}"/><a:ext cx="{x(width)}" cy="{x(height)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="square" anchor="{valign}" lIns="0" rIns="0" tIns="0" bIns="0"><a:normAutofit/></a:bodyPr><a:lstStyle/>{tx}</p:txBody></p:sp>')
        return sid

    def line(self, left: float, top: float, width: float, height: float, color: str = LINE, weight: float = 1, arrow: bool = False) -> None:
        sid = self._id()
        head = '<a:headEnd type="none"/><a:tailEnd type="triangle"/>' if arrow else ''
        self.shape(f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Line {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x(left)}" y="{x(top)}"/><a:ext cx="{x(width)}" cy="{x(height)}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{round(weight*12700)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>{head}</a:ln></p:spPr></p:sp>')

    def _id(self) -> int:
        sid = self.next_id
        self.next_id += 1
        return sid

    def xml(self) -> str:
        return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>{''.join(self.items)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'''


def pill(slide: Slide, left: int, top: int, width: int, title: str, body: str, fill: str = WHITE, accent: str = TEAL, fs: int = 16) -> None:
    slide.rect(left, top, width, 110, fill, line=LINE, radius=True)
    slide.rect(left, top, 7, 110, accent)
    slide.text(left + 22, top + 14, width - 42, 30, title, 17, NAVY, bold=True)
    slide.text(left + 22, top + 49, width - 42, 48, body, fs, MUTED, valign="t")


def build_slides() -> None:
    slides: list[Slide] = []
    # Cover
    s = Slide("", "Source: current main branch + Jira project backlog snapshot", kicker="ONLINE EXAMINATION MANAGEMENT SYSTEM")
    s.rect(0, 0, 16, 720, TEAL)
    s.text(78, 150, 700, 30, "PROJECT-WIDE DELIVERY REVIEW", 13, TEAL, bold=True, tracking=120)
    s.text(78, 200, 730, 150, "Online Examination\nManagement System", 38, NAVY, bold=True, valign="t")
    s.text(78, 370, 690, 82, "Requirements, design, MVP, quality, ethics, delivery and demonstration", 21, MUTED, valign="t")
    s.rect(78, 490, 570, 2, TEAL)
    s.text(78, 515, 650, 95, "Full Jira project lifecycle and product scope\nSeven assigned documentation items included", 14, NAVY, bold=True, valign="t")
    s.text(850, 218, 340, 34, "APPLICATION BASELINE", 11, TEAL, bold=True, tracking=90)
    s.text(850, 262, 340, 112, "Flask + SQLite\nServer-rendered web MVP", 20, NAVY, bold=True)
    s.text(850, 410, 340, 76, "main at d6a3618\nJira snapshot: 10 Dec 2026", 14, MUTED)
    s.rect(850, 525, 330, 78, "E5F3F2", line="9CCFCE", radius=True)
    s.text(870, 541, 292, 50, "Sprint 1: 6–20 Dec 2026\nTask-level dates unverified", 13, "145D67", bold=True)
    slides.append(s)

    # Product and architecture
    s = Slide("OEMS at a glance", "Source: README.md, src/app.py, src/schema.sql")
    s.text(72, 160, 505, 44, "A web MVP for timed MCQ exams", 22, NAVY, bold=True)
    s.text(72, 217, 500, 130, "Examiners author exams and questions. Students take timed attempts. Flask validates requests, stores state in SQLite, and calculates results.", 18, MUTED, valign="t")
    pill(s, 72, 400, 250, "Browser", "HTML, CSS, JavaScript", WHITE, TEAL)
    pill(s, 372, 400, 250, "Web application", "Flask routes + Jinja", WHITE, "486CAA")
    pill(s, 672, 400, 250, "Database", "SQLite via sqlite3", WHITE, "7958A5")
    pill(s, 972, 400, 240, "Results", "Score + pass/fail", WHITE, ORANGE)
    s.text(72, 565, 1120, 45, "One codebase serves both roles. No separate frontend framework or external database server is present.", 16, MUTED)
    slides.append(s)

    s = Slide("Two role-based workflows", "Source: src/app.py and src/templates/ on main")
    s.text(78, 163, 500, 35, "EXAMINER", 12, TEAL, bold=True, tracking=100)
    s.text(78, 213, 500, 185, "Create an exam\nSet duration and pass marks\nAdd, edit or delete MCQs\nReview results for owned exams", 19, NAVY, valign="t")
    s.rect(620, 174, 2, 390, LINE)
    s.text(680, 163, 500, 35, "STUDENT", 12, TEAL, bold=True, tracking=100)
    s.text(680, 213, 500, 185, "View available exams\nStart or resume one attempt\nAnswer and submit before time expires\nView score and answer breakdown", 19, NAVY, valign="t")
    s.rect(78, 464, 1100, 94, "E5F3F2", line="9CCFCE", radius=True)
    s.text(100, 481, 1050, 60, "The server records the start time and evaluates submitted choices. The question view omits the correct-option field.", 16, "145D67")
    slides.append(s)

    s = Slide("Data model supports the exam lifecycle", "Source: src/schema.sql | Six tables and relational constraints")
    boxes = [
        (78, 190, 270, "users", "id, email, password_hash, role"),
        (402, 190, 270, "exams", "id, title, duration, pass_marks, created_by"),
        (726, 190, 270, "questions", "exam_id, text, four options, key, marks"),
        (78, 410, 270, "attempts", "exam_id, student_id, start/submit, status"),
        (402, 410, 270, "answers", "attempt_id, question_id, selection"),
        (726, 410, 270, "results", "attempt_id, score, total, %, status"),
    ]
    for left, top, width, name, detail in boxes:
        s.rect(left, top, width, 130, WHITE, line=LINE, radius=True)
        s.text(left + 18, top + 15, width - 36, 32, name, 18, TEAL, bold=True)
        s.text(left + 18, top + 53, width - 36, 60, detail, 13, MUTED, valign="t")
    s.text(1040, 230, 190, 230, "Unique constraints\n• email\n• one attempt per exam/student\n• one answer per question/attempt\n\nForeign keys connect records.", 14, NAVY, valign="t")
    s.text(78, 585, 1100, 40, "SQLite foreign keys are enabled in each application connection. Exam and attempt records cascade to related dependent data as defined by the schema.", 14, MUTED)
    slides.append(s)

    s = Slide("Scrum creates a recurring inspection cycle", "Source: Scrum Guide (2020); OEMS process model in docs/OEMS-12-scrum-process.svg")
    labels = ["Product\nBacklog", "Sprint\nPlanning", "Sprint\nBacklog", "Sprint\nwork", "Increment", "Review +\nRetrospective"]
    colors = [TEAL, "298C8C", "486CAA", "6079B7", "7958A5", ORANGE]
    left0, width, gap, top = 72, 166, 28, 250
    for i, (label, color) in enumerate(zip(labels, colors)):
        left = left0 + i * (width + gap)
        s.rect(left, top, width, 100, WHITE, line=color, radius=True)
        s.rect(left, top, width, 9, color)
        s.text(left + 12, top + 23, width - 24, 58, label, 17, NAVY, bold=True, align="ctr")
        if i < len(labels) - 1:
            s.line(left + width + 4, top + 50, gap - 8, 0, MUTED, 1.5, arrow=True)
    s.rect(155, 430, 970, 100, "E5F3F2", line="9CCFCE", radius=True)
    s.text(180, 450, 920, 58, "Throughout: collaborate toward the Sprint Goal and check the Increment against a shared Definition of Done.", 16, "145D67", bold=True, align="ctr")
    s.text(95, 575, 1080, 50, "The repository does not verify Sprint length, event cadence, or who held formal Scrum accountabilities. This is a recommended model, not a historical claim.", 14, MUTED, italic=True)
    slides.append(s)

    s = Slide("WBS covers the full Jira project lifecycle", "Source: Jira project work areas, current app and docs/OEMS-13-wbs-risk-register.md")
    phases = [
        (80, "1  Discover", "Stakeholders, FR/NFR, stories, ethics"),
        (305, "2  Design", "Use cases, DFD, architecture, ER, sequence"),
        (530, "3  Build", "Flask, SQLite, roles, exam authoring"),
        (755, "4  Examine", "Timed attempts, answers, scoring, results"),
        (980, "5  Assure", "Tests, quality, report, slides, demo, evidence"),
    ]
    for idx, (left, head, detail) in enumerate(phases):
        color = TEAL if idx < 2 else ("486CAA" if idx < 4 else ORANGE)
        s.rect(left, 230, 195, 145, WHITE, line=LINE, radius=True)
        s.rect(left, 230, 195, 10, color)
        s.text(left + 15, 256, 165, 34, head, 16, NAVY, bold=True)
        s.text(left + 15, 300, 165, 62, detail, 14, MUTED, valign="t")
        if idx < len(phases) - 1:
            s.line(left + 198, 302, 25, 0, MUTED, 1.4, arrow=True)
    s.rect(80, 432, 1095, 108, "E5F3F2", line="9CCFCE", radius=True)
    s.text(106, 451, 1040, 68, "Dependencies run from agreed requirements through design and implementation to verification, repository linkage, final review and demo.", 16, "145D67", bold=True)
    s.text(80, 585, 1100, 45, "Scope follows Jira; the report distinguishes board status from source-verified implementation.", 14, MUTED)
    slides.append(s)

    s = Slide("Jira snapshot shows project work at different stages", "Observed on 10 December 2026 | OEMS Sprint 1: 6–20 December 2026")
    status_groups = [
        (78, "DONE", "OEMS-15/16/17/18\nDesign diagrams\nOEMS-19/20\nRepository + Flask/SQLite foundation", TEAL),
        (470, "IN PROGRESS", "OEMS-11/26 Requirements\nOEMS-27 Repository link\nOEMS-29 Timed exam flow\nOEMS-31 Test cases\nOEMS-33 Ethics", "486CAA"),
        (862, "TO DO", "OEMS-25 ER/schema artifact\nOEMS-32 Quality plan\nOEMS-34 Evidence\nOEMS-35 Report\nOEMS-36 Slides\nOEMS-37 Demo rehearsal", ORANGE),
    ]
    for left, title, body, color in status_groups:
        s.rect(left, 190, 340, 330, WHITE, line=LINE, radius=True)
        s.rect(left, 190, 340, 12, color)
        s.text(left + 20, 220, 300, 34, title, 17, color, bold=True)
        s.text(left + 20, 274, 300, 220, body, 16, NAVY, valign="t")
    s.text(78, 570, 1090, 55, "Status is a dated Jira snapshot, not a verification that every artifact is in the current Git branch. Board-visible 24 work items include parent and child work.", 14, MUTED, italic=True)
    slides.append(s)

    s = Slide("Sprint dates verified; project sequence remains relative", "Jira Sprint 1: 6–20 December 2026 | Work-package dates were not confirmed")
    rows = ["Requirements + scope", "Process + planning", "Flask + schema", "Auth + roles", "Exam authoring", "Student attempts", "Evaluation/results", "Quality checks", "Evidence/docs"]
    starts = [0, 0, 1, 1, 2, 3, 4, 3, 4]
    ends =   [1, 2, 3, 3, 4, 5, 5, 6, 6]
    leftbase, cell, top0, rowh = 360, 132, 206, 43
    for j in range(6):
        s.text(leftbase + j * cell, 168, cell, 26, f"W{j+1}", 13, NAVY, bold=True, align="ctr")
    for i, name in enumerate(rows):
        y = top0 + i * rowh
        s.text(72, y + 4, 270, 27, name, 13, MUTED)
        s.line(leftbase, y + 34, cell * 6, 0, LINE, 0.6)
        color = [TEAL, "298C8C", "486CAA", "6079B7", "7958A5", "8D65B4", "A25C8C", ORANGE, "556575"][i]
        s.rect(leftbase + starts[i] * cell + 6, y + 5, (ends[i] - starts[i]) * cell - 12, 25, color, radius=True)
    s.text(72, 625, 1110, 35, "W1-W6 show project sequence; they are not mapped to the two-week Sprint or issue dates.", 15, "9B4D1B", bold=True)
    slides.append(s)

    s = Slide("Quality plan turns risks into checks", "Source: docs/OEMS-32-quality-plan.md; current main implementation baseline")
    items = [
        (72, 174, "Access", "Role + ownership tests", TEAL),
        (455, 174, "Scoring", "Known answer-set checks", "486CAA"),
        (838, 174, "Timing", "Deadline + grace boundaries", "7958A5"),
        (72, 345, "Data", "Constraints + persistence", "6079B7"),
        (455, 345, "Usability", "Keyboard + accessibility", "A25C8C"),
        (838, 345, "Release", "Review + evidence record", ORANGE),
    ]
    for left, top, title, detail, color in items:
        pill(s, left, top, 340, title, detail, WHITE, color, 15)
    s.rect(72, 530, 1105, 75, "FFF1E2", line="E9C79E", radius=True)
    s.text(94, 544, 1055, 50, "Current main has no test suite. These are proposed checks; no pass results are claimed.", 15, "8B4C18", bold=True)
    slides.append(s)

    s = Slide("Risk controls need evidence before release", "Source: docs/OEMS-13-wbs-risk-register.md and docs/OEMS-32-quality-plan.md")
    risks = [
        ("Security", "Development secret fallback, debug mode, no CSRF tokens on main"),
        ("Exam fairness", "Question edits after attempts; pass marks may exceed total"),
        ("Reliability", "No backup/restore utility or tests on current main"),
        ("Delivery", "Jira dates and genuine evidence screenshots still required"),
    ]
    for i, (title, detail) in enumerate(risks):
        y = 175 + i * 108
        s.rect(78, y, 1090, 82, WHITE, line=LINE, radius=True)
        s.rect(78, y, 10, 82, [TEAL, "7958A5", ORANGE, "486CAA"][i])
        s.text(105, y + 14, 190, 26, title, 17, NAVY, bold=True)
        s.text(315, y + 14, 825, 52, detail, 15, MUTED)
    s.text(78, 620, 1080, 30, "These are source-based risk observations and planning ratings, not recorded incidents.", 13, MUTED, italic=True)
    slides.append(s)

    s = Slide("Submission evidence and next steps", "Source: docs/OEMS-34-evidence/README.md")
    todo = [
        ("01", "Review each deliverable", "Confirm scope, schedule assumptions, and quality criteria."),
        ("02", "Capture Jira evidence", "Board, Timeline, and issue completion after actual updates."),
        ("03", "Commit and push", "Capture repository folder and commit list from GitHub."),
        ("04", "Link and close issues", "Attach files to OEMS-12/13/14/32/34/35/36 and mark Done per team process."),
    ]
    for i, (num, title, desc) in enumerate(todo):
        y = 170 + i * 116
        s.rect(82, y, 70, 66, "E5F3F2", line="9CCFCE", radius=True)
        s.text(88, y + 14, 58, 36, num, 20, "145D67", bold=True, align="ctr")
        s.text(180, y + 2, 330, 34, title, 18, NAVY, bold=True)
        s.text(180, y + 40, 930, 42, desc, 15, MUTED)
    s.rect(82, 630, 1085, 36, "FFF1E2", line="E9C79E", radius=True)
    s.text(96, 635, 1050, 26, "No screenshots are included until genuine captures are made.", 13, "8B4C18", bold=True)
    slides.append(s)

    # Replace page-number placeholder with actual numbers.
    for index, slide in enumerate(slides, start=1):
        # footer placeholder is last text item but set directly via a small overlay for reliable numbering
        slide.rect(1162, 681, 54, 20, PALE)
        slide.text(1170, 682, 42, 18, f"{index:02d} / {len(slides):02d}", 8, MUTED, align="r")

    write_pptx(slides)


def write_pptx(slides: list[Slide]) -> None:
    content_types = ['''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/><Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/><Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/><Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>''']
    for i in range(1, len(slides) + 1):
        content_types.append(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
    content_types.append('</Types>')
    slide_ids = ''.join(f'<p:sldId id="{255+i}" r:id="rId{i+1}"/>' for i in range(1, len(slides) + 1))
    rels = ''.join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>' for i in range(1, len(slides) + 1))
    rels = '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>' + rels
    pres = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>{slide_ids}</p:sldIdLst><p:sldSz cx="12192000" cy="6858000" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle><a:defPPr><a:defRPr lang="en-US"/></a:defPPr></p:defaultTextStyle></p:presentation>'''
    root_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/></Relationships>'''
    presentation_rels = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rels}</Relationships>'''
    master = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" tx1="dk1" tx2="dk2" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle><a:lvl1pPr><a:defRPr sz="3000"/></a:lvl1pPr></p:titleStyle><p:bodyStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:bodyStyle><p:otherStyle><a:defRPr sz="1600"/></p:otherStyle></p:txStyles></p:sldMaster>'''
    master_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/></Relationships>'''
    layout = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1"><p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'''
    layout_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>'''
    theme = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="OEMS"><a:themeElements><a:clrScheme name="OEMS"><a:dk1><a:srgbClr val="142D4E"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="53687D"/></a:dk2><a:lt2><a:srgbClr val="F4F7FB"/></a:lt2><a:accent1><a:srgbClr val="147D86"/></a:accent1><a:accent2><a:srgbClr val="486CAA"/></a:accent2><a:accent3><a:srgbClr val="7958A5"/></a:accent3><a:accent4><a:srgbClr val="C17B35"/></a:accent4><a:accent5><a:srgbClr val="A25C8C"/></a:accent5><a:accent6><a:srgbClr val="6079B7"/></a:accent6><a:hlink><a:srgbClr val="147D86"/></a:hlink><a:folHlink><a:srgbClr val="7958A5"/></a:folHlink></a:clrScheme><a:fontScheme name="OEMS"><a:majorFont><a:latin typeface="Arial"/></a:majorFont><a:minorFont><a:latin typeface="Arial"/></a:minorFont></a:fontScheme><a:fmtScheme name="OEMS"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'''
    with zipfile.ZipFile(PPTX_OUT, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ''.join(content_types))
        z.writestr("_rels/.rels", root_rels)
        z.writestr("ppt/presentation.xml", pres)
        z.writestr("ppt/_rels/presentation.xml.rels", presentation_rels)
        z.writestr("ppt/slideMasters/slideMaster1.xml", master)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", master_rels)
        z.writestr("ppt/slideLayouts/slideLayout1.xml", layout)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", layout_rels)
        z.writestr("ppt/theme/theme1.xml", theme)
        for i, slide in enumerate(slides, start=1):
            z.writestr(f"ppt/slides/slide{i}.xml", slide.xml())
            slide_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/></Relationships>'''
            z.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", slide_rels)


if __name__ == "__main__":
    build_pdf()
    build_slides()
    print(f"Created {PDF_OUT}")
    print(f"Created {PPTX_OUT}")
