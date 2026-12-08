"""Shared ReportLab styling for the SEN4013 deliverables (report, tools review, declaration)."""

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

SUP = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("Serif", SUP + "Georgia.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", SUP + "Georgia Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Italic", SUP + "Georgia Italic.ttf"))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", SUP + "Georgia Bold Italic.ttf"))
pdfmetrics.registerFont(TTFont("Sans", SUP + "Arial.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", SUP + "Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Italic", SUP + "Arial Italic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", SUP + "Courier New.ttf"))
pdfmetrics.registerFont(TTFont("Mono-Bold", SUP + "Courier New Bold.ttf"))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic", boldItalic="Serif-BoldItalic")
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-Bold")
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")

INK = colors.HexColor("#1f2933")
MUTED = colors.HexColor("#616e7c")
ACCENT = colors.HexColor("#0b6e4f")
RULE = colors.HexColor("#cbd2d9")
HEAD_BG = colors.HexColor("#e4ebe8")
ZEBRA = colors.HexColor("#f5f7f6")
PASS = colors.HexColor("#0b6e4f")
FAIL = colors.HexColor("#b42318")

S = {}
S["body"] = ParagraphStyle("body", fontName="Serif", fontSize=10.2, leading=14.6, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6)
S["bodyleft"] = ParagraphStyle("bodyleft", parent=S["body"], alignment=TA_LEFT)
S["bullet"] = ParagraphStyle("bullet", parent=S["body"], leftIndent=14, bulletIndent=3, spaceAfter=3)
S["h1"] = ParagraphStyle("h1", fontName="Sans-Bold", fontSize=16, leading=20, textColor=ACCENT, spaceBefore=14, spaceAfter=8)
S["h2"] = ParagraphStyle("h2", fontName="Sans-Bold", fontSize=12.4, leading=16, textColor=INK, spaceBefore=10, spaceAfter=5)
S["h3"] = ParagraphStyle("h3", fontName="Sans-Bold", fontSize=10.6, leading=14, textColor=INK, spaceBefore=7, spaceAfter=3)
S["caption"] = ParagraphStyle("caption", fontName="Sans-Italic", fontSize=8.6, leading=11, textColor=MUTED, spaceBefore=3, spaceAfter=9)
S["cell"] = ParagraphStyle("cell", fontName="Sans", fontSize=8.2, leading=10.2, textColor=INK)
S["cellb"] = ParagraphStyle("cellb", parent=S["cell"], fontName="Sans-Bold")
S["cellmono"] = ParagraphStyle("cellmono", fontName="Mono", fontSize=7.6, leading=9.6, textColor=INK)
S["cellsmall"] = ParagraphStyle("cellsmall", parent=S["cell"], fontSize=7.2, leading=9)
S["code"] = ParagraphStyle("code", fontName="Mono", fontSize=8.4, leading=11, textColor=INK, backColor=ZEBRA,
                           borderPadding=(5, 6, 5, 6), leftIndent=6, rightIndent=6, spaceBefore=4, spaceAfter=9)
S["title"] = ParagraphStyle("title", fontName="Sans-Bold", fontSize=25, leading=31, textColor=INK, alignment=TA_LEFT, spaceAfter=10)
S["subtitle"] = ParagraphStyle("subtitle", fontName="Serif", fontSize=13, leading=18, textColor=MUTED, spaceAfter=24)
S["meta"] = ParagraphStyle("meta", fontName="Sans", fontSize=10, leading=15, textColor=INK)
S["h1nt"] = ParagraphStyle("h1nt", fontName="Sans-Bold", fontSize=16, leading=20, textColor=ACCENT, spaceBefore=14, spaceAfter=8)
S["toc1"] = ParagraphStyle("toc1", fontName="Sans-Bold", fontSize=10, leading=15, leftIndent=0)
S["toc2"] = ParagraphStyle("toc2", fontName="Sans", fontSize=9.4, leading=13, leftIndent=16, textColor=INK)
S["center"] = ParagraphStyle("center", parent=S["body"], alignment=TA_CENTER)
S["ref"] = ParagraphStyle("ref", parent=S["body"], fontSize=9.2, leading=12.6, leftIndent=18, firstLineIndent=-18, alignment=TA_LEFT, spaceAfter=4)


def P(text, style="body"):
    return Paragraph(text, S[style])


def esc(value):
    return escape(str(value))


def bullets(items, style="bullet"):
    return [Paragraph(t, S[style], bulletText="•") for t in items]


def code(text):
    return Paragraph(escape(text).replace("\n", "<br/>").replace("  ", "&nbsp;&nbsp;"), S["code"])


def table(rows, widths, header=True, zebra=True, font="cell", valign="TOP", extra=()):
    """rows: list of lists of str/Paragraph. Strings are wrapped in Paragraph(style=font)."""
    data = []
    for r, row in enumerate(rows):
        out = []
        for cell in row:
            if isinstance(cell, str):
                out.append(Paragraph(cell, S["cellb" if (header and r == 0) else font]))
            else:
                out.append(cell)
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("VALIGN", (0, 0), (-1, -1), valign),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), HEAD_BG), ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT)]
    if zebra:
        for i in range(1 if header else 0, len(data)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), ZEBRA))
    style += list(extra)
    t.setStyle(TableStyle(style))
    return t


class Doc(BaseDocTemplate):
    """A4 document with running header/footer and a table of contents fed by h1/h2."""

    def __init__(self, filename, running_title, **kw):
        super().__init__(filename, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                         topMargin=2.3 * cm, bottomMargin=2.2 * cm, **kw)
        self.running_title = running_title
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([
            PageTemplate(id="first", frames=[frame], onPage=lambda c, d: None),
            PageTemplate(id="rest", frames=[frame], onPage=self._decorate),
        ])
        self._heading_no = 0

    def beforeDocument(self):
        self._heading_no = 0  # keys must be identical in every multiBuild pass

    def _decorate(self, canv, doc):
        canv.saveState()
        w, h = A4
        canv.setFont("Sans", 8)
        canv.setFillColor(MUTED)
        canv.drawString(self.leftMargin, h - 1.45 * cm, self.running_title)
        canv.drawRightString(w - self.rightMargin, 1.3 * cm, f"Page {doc.page}")
        canv.setStrokeColor(RULE)
        canv.setLineWidth(0.5)
        canv.line(self.leftMargin, h - 1.6 * cm, w - self.rightMargin, h - 1.6 * cm)
        canv.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ("h1", "h2"):
            level = 0 if flowable.style.name == "h1" else 1
            text = flowable.getPlainText()
            key = f"h{self._heading_no}"
            self._heading_no += 1
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=level, closed=level > 0)
            self.notify("TOCEntry", (level, escape(text), self.page, key))


def toc():
    t = TableOfContents()
    t.levelStyles = [S["toc1"], S["toc2"]]
    t.dotsMinLevel = 0
    return t


__all__ = ["P", "S", "esc", "bullets", "code", "table", "Doc", "toc", "cm", "Spacer", "KeepTogether",
           "colors", "ACCENT", "MUTED", "PASS", "FAIL", "RULE", "HEAD_BG", "ZEBRA", "INK"]
