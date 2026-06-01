# -*- coding: utf-8 -*-
"""
Generator fuer die Projektmappe "Wissenschaftsleugnung" als Word-Dokument
(Pro Badge). Editorial-Layout mit Bernstein-Akzent, deutlich abweichend
vom Desinformation-Dokument.
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------- Farben
FONT = "Helvetica"
INK = RGBColor(0x1A, 0x1D, 0x29)
AMBER = RGBColor(0xE6, 0x7E, 0x22)
TEAL = RGBColor(0x16, 0xA0, 0x85)
RED = RGBColor(0xC0, 0x39, 0x2B)
GRAY = RGBColor(0x6E, 0x76, 0x81)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

AMBERHEX = "E67E22"
INKHEX = "1A1D29"
TEALHEX = "16A085"
REDHEX = "C0392B"
RULEHEX = "D9DEE5"


# ---------------------------------------------------------------- Helfer
def style_run(run, size=11, bold=False, italic=False, color=None,
               spacing=None, caps=False):
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if color is not None:
        f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    if spacing is not None:
        sp = OxmlElement('w:spacing')
        sp.set(qn('w:val'), str(int(spacing * 20)))
        rpr.append(sp)
    if caps:
        c = OxmlElement('w:caps')
        c.set(qn('w:val'), 'true')
        rpr.append(c)


def para_border(p, side, hexc, size=12):
    pPr = p._p.get_or_add_pPr()
    bdr = pPr.find(qn('w:pBdr'))
    if bdr is None:
        bdr = OxmlElement('w:pBdr'); pPr.append(bdr)
    e = OxmlElement('w:' + side)
    e.set(qn('w:val'), 'single')
    e.set(qn('w:sz'), str(size))
    e.set(qn('w:space'), '4')
    e.set(qn('w:color'), hexc)
    bdr.append(e)


def set_cell_bg(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexc)
    tcPr.append(shd)


def cell_margins(cell, top=120, start=140, bottom=120, end=140):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement('w:tcMar')
    for name, val in (('top', top), ('start', start),
                      ('bottom', bottom), ('end', end)):
        e = OxmlElement('w:' + name)
        e.set(qn('w:w'), str(val))
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    tcPr.append(mar)


def cell_borders(cell, top=None, left=None, bottom=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement('w:tcBorders')
    for name, val in (('top', top), ('left', left),
                      ('bottom', bottom), ('right', right)):
        e = OxmlElement('w:' + name)
        if val is None:
            e.set(qn('w:val'), 'nil')
        else:
            sz, color = val
            e.set(qn('w:val'), 'single')
            e.set(qn('w:sz'), str(sz))
            e.set(qn('w:space'), '0')
            e.set(qn('w:color'), color)
        b.append(e)
    tcPr.append(b)


def table_full_width(table):
    tblPr = table._tbl.tblPr
    w = OxmlElement('w:tblW')
    w.set(qn('w:w'), '5000')
    w.set(qn('w:type'), 'pct')
    tblPr.append(w)


def clear_table_borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for n in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + n)
        e.set(qn('w:val'), 'nil')
        b.append(e)
    tblPr.append(b)


def add_field(p, instr, placeholder=""):
    r = p.add_run()
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = instr
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve')
    t.text = placeholder
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end')
    for x in (b, it, sep, t, e):
        r._r.append(x)
    return r


def set_update_fields(doc):
    settings = doc.settings.element
    el = OxmlElement('w:updateFields')
    el.set(qn('w:val'), 'true')
    settings.insert(0, el)


# ---------------------------------------------------------------- Bausteine
def spacer(doc, pts=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    style_run(p.add_run(""), size=pts)


def lead(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(10)
    style_run(p.add_run(text), size=12, italic=True, color=GRAY)


def body(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(6)
    style_run(p.add_run(text), size=11)


def sub(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    style_run(p.add_run("▪  "), size=9.5, bold=True, color=AMBER)
    style_run(p.add_run(text), size=9.5, bold=True, color=AMBER,
               caps=True, spacing=0.6)


def bullet(doc, text, lead_text=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6)
    pf.first_line_indent = Cm(-0.6)
    pf.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_run(p.add_run("—  "), size=11, bold=True, color=AMBER)
    if lead_text:
        style_run(p.add_run(lead_text), size=11, bold=True, color=INK)
    style_run(p.add_run(text), size=11)


def numbered(doc, n, text, lead_text=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.9)
    pf.first_line_indent = Cm(-0.9)
    pf.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_run(p.add_run("%02d   " % n), size=11, bold=True, color=AMBER)
    if lead_text:
        style_run(p.add_run(lead_text), size=11, bold=True, color=INK)
    style_run(p.add_run(text), size=11)


def callout(doc, label, text, color, hexc):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_full_width(t)
    clear_table_borders(t)
    c = t.cell(0, 0)
    cell_borders(c, top=(10, hexc), bottom=(10, hexc), left=None,
                  right=None)
    cell_margins(c, 140, 0, 140, 0)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    style_run(p.add_run(label.upper()), size=9, bold=True, color=color,
               caps=True, spacing=0.5)
    p2 = c.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p2.paragraph_format.space_after = Pt(0)
    style_run(p2.add_run(text), size=10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def merke(doc, t):
    callout(doc, "Kernidee", t, AMBER, AMBERHEX)


def tip(doc, t):
    callout(doc, "Tipp", t, TEAL, TEALHEX)


def warn(doc, t):
    callout(doc, "Achtung", t, RED, REDHEX)


def dtable(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_full_width(t)
    clear_table_borders(t)
    for i, h in enumerate(headers):
        c = t.cell(0, i)
        cell_margins(c, 80, 80, 80, 80)
        cell_borders(c, top=None, left=None, right=None,
                      bottom=(14, AMBERHEX))
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        style_run(p.add_run(h.upper()), size=9, bold=True, color=AMBER,
                   spacing=0.5)
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        last = (ridx == len(rows) - 1)
        for i, val in enumerate(row):
            c = cells[i]
            cell_margins(c, 90, 80, 90, 80)
            cell_borders(c, top=None, left=None, right=None,
                          bottom=(4, RULEHEX))
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            for j, seg in enumerate(val.split("\n")):
                if j > 0:
                    p = c.add_paragraph()
                    p.paragraph_format.space_after = Pt(0)
                style_run(p.add_run(seg), size=10, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def head(doc, code, title, first=False):
    if not first:
        doc.add_page_break()
    if not code:
        h = doc.add_paragraph(style='Heading 1')
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        style_run(h.add_run(title), size=22, bold=True, color=INK)
        rp = doc.add_paragraph()
        rp.paragraph_format.space_after = Pt(12)
        para_border(rp, 'bottom', AMBERHEX, size=22)
        style_run(rp.add_run(""), size=2)
        return
    # geteiltes Heading: Tabelle mit Code links und Titel rechts
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_full_width(t)
    clear_table_borders(t)
    # Breiten setzen
    left = t.cell(0, 0); right = t.cell(0, 1)
    left.width = Cm(5.0)
    right.width = Cm(11.7)
    cell_margins(left, 60, 0, 60, 200)
    cell_margins(right, 60, 200, 60, 0)
    cell_borders(left, top=None, bottom=None, left=None,
                  right=(22, AMBERHEX))
    cell_borders(right, top=None, bottom=None, left=None, right=None)
    lp = left.paragraphs[0]
    lp.paragraph_format.space_after = Pt(0)
    style_run(lp.add_run(code), size=44, bold=True, color=AMBER)
    rp = right.paragraphs[0]
    rp.paragraph_format.space_after = Pt(0)
    # Heading 1 fuer Inhaltsverzeichnis: Style auf Absatz setzen
    rp.style = doc.styles['Heading 1']
    rp.paragraph_format.keep_with_next = True
    style_run(rp.add_run("%s  %s" % (code, title)), size=22, bold=True,
               color=INK)
    # duenne Linie darunter
    rule = doc.add_paragraph()
    rule.paragraph_format.space_before = Pt(8)
    rule.paragraph_format.space_after = Pt(12)
    para_border(rule, 'bottom', RULEHEX, size=6)
    style_run(rule.add_run(""), size=2)


# ---------------------------------------------------------------- Dokument
doc = Document()

normal = doc.styles['Normal']
normal.font.name = FONT
normal.font.size = Pt(11)
normal.font.color.rgb = INK
rpr = normal.element.get_or_add_rPr()
rf = OxmlElement('w:rFonts')
for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
    rf.set(qn(a), FONT)
rpr.append(rf)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15

h1 = doc.styles['Heading 1']
h1.font.name = FONT
h1.font.color.rgb = INK
h1.paragraph_format.space_before = Pt(0)
h1.paragraph_format.space_after = Pt(0)

sec = doc.sections[0]
sec.page_height = Cm(29.7)
sec.page_width = Cm(21.0)
sec.top_margin = Cm(2.4)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.6)
sec.right_margin = Cm(2.6)
sec.different_first_page_header_footer = True

# Kopfzeile (ab Seite 2): links amber Theme, rechts gray Badge
hp = sec.header.paragraphs[0]
hp_t = OxmlElement('w:tabs')
ts = OxmlElement('w:tab'); ts.set(qn('w:val'), 'right')
ts.set(qn('w:pos'), '9072')  # 16 cm
hp_t.append(ts)
hp._p.get_or_add_pPr().append(hp_t)
style_run(hp.add_run("WISSENSCHAFTSLEUGNUNG"), size=8, bold=True,
           color=AMBER, caps=True, spacing=0.5)
hp.add_run("\t")
style_run(hp.add_run("PRO BADGE"), size=8, color=GRAY, caps=True,
           spacing=0.5)
para_border(hp, 'bottom', RULEHEX, size=4)

# Fusszeile (ab Seite 2): rechts amber Bold "XX / YY"
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_field(fp, " PAGE ", "1")
style_run(fp.add_run("  /  "), size=9, bold=True, color=AMBER)
add_field(fp, " NUMPAGES ", "1")
for r in fp.runs:
    style_run(r, size=9, bold=True, color=AMBER)

set_update_fields(doc)

# ---------------------------------------------------------------- TITELSEITE
spacer(doc, 16)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
style_run(p.add_run(
    "DIGITAL SCIENCES    ·    PRO BADGE    ·    AKTIVITÄT 4"),
    size=10, bold=True, color=AMBER, spacing=0.8)

spacer(doc, 12)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
style_run(p.add_run("4.4"), size=90, bold=True, color=AMBER)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
style_run(p.add_run("WISSENSCHAFTS"), size=42, bold=True, color=INK)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
style_run(p.add_run("LEUGNUNG"), size=42, bold=True, color=INK)

# duenner amber Balken (nicht volle Breite)
rule = doc.add_paragraph()
rule.paragraph_format.space_before = Pt(12)
rule.paragraph_format.space_after = Pt(6)
rule.paragraph_format.right_indent = Cm(10)
para_border(rule, 'bottom', AMBERHEX, size=28)
style_run(rule.add_run(""), size=2)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
style_run(p.add_run(
    "Erkennen, wo Behauptungen aufhören und Wissenschaft beginnt."),
    size=13, italic=True, color=GRAY)

spacer(doc, 18)

# Info-Tabelle (zwei Spalten, ohne Fuellung, mit duennen Linien)
info = doc.add_table(rows=0, cols=2)
info.alignment = WD_TABLE_ALIGNMENT.CENTER
table_full_width(info)
clear_table_borders(info)
rows = [
    ("THEMENBEREICH",
     "Das World Wide Web, sein Netzwerk und ich!"),
    ("ABZEICHEN", "Pro Badge — Aktivität 4"),
    ("THEMA", "4.4  Wissenschaftsleugnung"),
    ("GRUPPENMITGLIED 1", "[Vorname1 Nachname1]"),
    ("GRUPPENMITGLIED 2", "[Vorname2 Nachname2]"),
    ("KLASSE", "[Klasse]"),
    ("SCHULJAHR", "2025 / 2026"),
]
for i, (k, v) in enumerate(rows):
    r = info.add_row()
    lc, rc = r.cells
    lc.width = Cm(5.5); rc.width = Cm(11.2)
    cell_margins(lc, 120, 0, 120, 0); cell_margins(rc, 120, 0, 120, 0)
    top = (4, RULEHEX) if i == 0 else None
    cell_borders(lc, top=top, bottom=(4, RULEHEX), left=None, right=None)
    cell_borders(rc, top=top, bottom=(4, RULEHEX), left=None, right=None)
    lp = lc.paragraphs[0]; lp.paragraph_format.space_after = Pt(0)
    style_run(lp.add_run(k), size=8, bold=True, color=AMBER, spacing=0.5)
    rp = rc.paragraphs[0]; rp.paragraph_format.space_after = Pt(0)
    style_run(rp.add_run(v), size=11.5, color=INK)

spacer(doc, 20)
p = doc.add_paragraph()
style_run(p.add_run("„Eppur si muove.“  — Galileo Galilei"), size=11,
           italic=True, color=GRAY)

doc.add_page_break()

# ---------------------------------------------------------------- INHALT
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
style_run(p.add_run("I N H A L T"), size=14, bold=True, color=AMBER,
           spacing=2.5)
rule = doc.add_paragraph()
rule.paragraph_format.space_before = Pt(2)
rule.paragraph_format.space_after = Pt(10)
para_border(rule, 'bottom', AMBERHEX, size=18)
style_run(rule.add_run(""), size=2)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(10)
style_run(p.add_run(
    "Hinweis: In Word mit Rechtsklick auf das Verzeichnis → "
    "„Felder aktualisieren“ die Seitenzahlen einfügen."),
    size=9.5, italic=True, color=GRAY)

p = doc.add_paragraph()
add_field(p, 'TOC \\o "1-1" \\h \\z \\u',
          "Das Inhaltsverzeichnis wird beim Öffnen aktualisiert.")
for r in p.runs:
    style_run(r, size=11, color=INK)

doc.add_page_break()


# ============================================================== INHALT
head(doc, "4.4.1", "Einführung in das Thema", first=True)

lead(doc, "Wissenschaft lebt vom Zweifel. Ein guter Forscher prüft, "
          "hinterfragt und überprüft. Wissenschaftsleugnung tut das "
          "Gegenteil: Sie verwirft erwiesene Erkenntnisse nicht trotz, "
          "sondern wegen der Beweise.")

sub(doc, "Was bedeutet Wissenschaftsleugnung?")
body(doc, "Wissenschaftsleugnung bezeichnet das systematische "
          "Bestreiten oder Verzerren wissenschaftlicher Erkenntnisse, "
          "obwohl es einen breiten Konsens unter Fachleuten und "
          "stichhaltige Belege gibt. Sie ist nicht dasselbe wie "
          "gesunde Skepsis, sondern ihr Gegenstück.")

sub(doc, "Skepsis ist nicht Leugnung")
dtable(doc,
       ["Wissenschaftliche Skepsis", "Wissenschaftsleugnung"],
       [["Fragt: „Wie wissen wir das?“",
         "Sagt: „Das stimmt nicht, egal was die Belege zeigen.“"],
        ["Lässt sich von guten Belegen überzeugen.",
         "Lässt sich von Belegen nicht überzeugen."],
        ["Verändert die eigene Meinung bei neuen Daten.",
         "Hält an der Meinung trotz neuer Daten fest."],
        ["Nutzt anerkannte Methoden (Studien, Peer-Review).",
         "Beruft sich auf Pseudo-Experten und Anekdoten."]])

sub(doc, "FLICC — fünf typische Strategien")
bullet(doc, "Personen ohne echte Fachexpertise oder mit "
            "Interessenkonflikten werden als „Experten“ präsentiert.",
       "Fake Experts (Pseudo-Experten):  ")
bullet(doc, "Falsche Schlüsse — Strohmann, Ad hominem, falsche "
            "Analogien.", "Logical Fallacies (Denkfehler):  ")
bullet(doc, "100 %ige Sicherheit fordern, die die Wissenschaft nie "
            "liefern kann.", "Impossible Expectations:  ")
bullet(doc, "Einzelne Studien oder Daten werden aus dem Kontext "
            "gerissen, der Gesamt-Konsens ausgeblendet.",
       "Cherry Picking (Rosinenpickerei):  ")
bullet(doc, "Wissenschaft wird als großer „Schwindel“ eines "
            "unsichtbaren Komplotts dargestellt.",
       "Conspiracy Theories:  ")

sub(doc, "Klassische Felder der Leugnung")
bullet(doc, "Klimawandel — der weltweite Konsens wird bestritten.")
bullet(doc, "Impfungen — bewährte Schutzmaßnahmen werden in Frage "
            "gestellt.")
bullet(doc, "Evolution — durch Schöpfungsmythen ersetzt.")
bullet(doc, "Form der Erde — die „Flat-Earth“-Bewegung leugnet die "
            "Kugelgestalt.")
bullet(doc, "HIV/AIDS, 5G-Mobilfunk, Mondlandung 1969 — weitere "
            "klassische Beispiele.")

sub(doc, "Warum ist das gefährlich?")
body(doc, "Wer wissenschaftliche Erkenntnisse leugnet, gefährdet die "
          "eigene und fremde Gesundheit (z. B. beim Thema Impfungen), "
          "verzögert wichtige politische Entscheidungen (z. B. "
          "Klimaschutz) und schwächt das Vertrauen in Bildung und "
          "Wissenschaft insgesamt.")

merke(doc, "Wissenschaftliche Erkenntnisse sind nicht „eine Meinung "
           "unter vielen“. Sie sind das Ergebnis systematischer "
           "Forschung, gegenseitiger Prüfung und langer Erfahrung.")


# -------------------------------------------------------------- 4.4.2
head(doc, "4.4.2", "Videobeweis für die Theorie der flachen Erde")

lead(doc, "In dieser Aktivität wird das im Unterricht gesehene Video "
          "analysiert. Ziel ist es, die Argumente der Flacherdler "
          "genau zu erfassen und mit wissenschaftlichem Wissen zu "
          "vergleichen.")

sub(doc, "Beobachtungsraster zum Video")
numbered(doc, 1, "Welche Hauptbehauptung wird im Video aufgestellt?")
numbered(doc, 2, "Welche „Beweise“ werden vorgeführt?")
numbered(doc, 3, "Wer kommt als „Experte“ zu Wort? Welche "
                 "Qualifikation hat diese Person?")
numbered(doc, 4, "Welche Argumente klingen auf den ersten Blick "
                 "logisch?")
numbered(doc, 5, "Wo erkennt ihr FLICC-Strategien?")

sub(doc, "Typische Flacherdler-Behauptungen und ihre Entkräftung")
dtable(doc,
       ["Behauptung im Video", "„Beweis“ der Flacherdler",
        "Wissenschaftliche Antwort"],
       [["Wasseroberflächen sind immer flach.",
         "Lasermessungen über Seen, scheinbar fehlende Krümmung.",
         "Auf großen Strecken folgt Wasser der Krümmung; die "
         "Atmosphäre verzerrt die Sicht (Refraktion). Schiffe "
         "verschwinden hinter dem Horizont — Rumpf zuerst."],
        ["Es gibt keine sichtbare Erdkrümmung.",
         "Fotos vom Boden aus.",
         "Aus großer Höhe (Flugzeug, Ballon, ISS) sofort sichtbar. "
         "Erdradius rund 6371 km — auf 1 km nur etwa 8 cm Absenkung."],
        ["NASA-Bilder sind alle gefälscht.",
         "Behauptung ohne Beleg.",
         "Aufnahmen tausender unabhängiger Satelliten weltweit "
         "(ESA, JAXA, ISRO, CNSA, Roskosmos); Astronauten "
         "verschiedener Nationen; GPS funktioniert nur mit "
         "Kugelmodell."],
        ["Eine Drehung der Erde würden wir spüren.",
         "Bauchgefühl, Alltagswahrnehmung.",
         "Die Atmosphäre rotiert mit; gleichförmige Bewegung wird "
         "nicht gespürt. Coriolis-Effekt und Foucault-Pendel beweisen "
         "die Rotation messbar."],
        ["Der Horizont bleibt immer auf Augenhöhe.",
         "Persönliche Beobachtung.",
         "Stimmt nur in geringer Höhe. Vom Flugzeug aus sinkt der "
         "Horizont sichtbar unter die Augenhöhe."]])

sub(doc, "Eure Notizen aus dem Video")
body(doc, "[Hier eure konkreten Beobachtungen aus dem "
          "Unterrichtsvideo eintragen: Welche Argumente fielen euch "
          "am stärksten auf? Habt ihr eines davon vorher schon im "
          "Internet gesehen? Wo seht ihr FLICC-Strategien?]")

tip(doc, "Bei einer Behauptung gegen den wissenschaftlichen Konsens "
         "lohnt sich die Frage: Wer hätte ein Interesse, daran zu "
         "glauben — und welches große Bild müsste „falsch“ sein, "
         "damit die Behauptung stimmt?")


# -------------------------------------------------------------- 4.4.3
head(doc, "4.4.3", "Analyse des fiktiven Profils auf digi-buch.lu")

lead(doc, "In dieser Aktivität wird das vorgegebene fiktive Profil "
          "aus dem digi-buch.lu untersucht. Ziel ist es, die typischen "
          "Muster eines Kontos zu erkennen, das wissenschaftliche "
          "Erkenntnisse leugnet.")

sub(doc, "Checkliste — worauf bei einem Leugner-Profil achten?")
bullet(doc, "Klima, Impfungen, Erdform, Evolution, 5G — was wird "
            "konkret bestritten?", "Thema der Leugnung:  ")
bullet(doc, "Werden Personen ohne Fachexpertise als „Experten“ "
            "präsentiert?", "Pseudo-Experten:  ")
bullet(doc, "Welche der fünf FLICC-Strategien sind erkennbar?",
       "FLICC-Muster:  ")
bullet(doc, "Wird auf einen großen „Komplott“ der Wissenschaft "
            "verwiesen?", "Verschwörung:  ")
bullet(doc, "Werden seriöse Studien zitiert — oder nur Anekdoten und "
            "Einzelbeispiele?", "Belege:  ")
bullet(doc, "Sachlich, emotional, aggressiv? Großbuchstaben und "
            "Ausrufezeichen?", "Tonfall:  ")
bullet(doc, "Werden Produkte, Bücher oder Kurse verkauft?",
       "Wirtschaftliches Interesse:  ")

sub(doc, "Beispielhafte Analyse (Muster)")
dtable(doc,
       ["Kategorie", "Beobachtung (Muster)"],
       [["Plattform", "X (ehemals Twitter)"],
        ["Profilname", "@TrueScience_Free"],
        ["Thema der Leugnung", "Klimawandel"],
        ["„Experten“", "Ein pensionierter Ingenieur ohne "
         "Klima-Fachausbildung."],
        ["FLICC-Strategien", "Fake Experts, Cherry Picking, "
         "Verschwörungserzählungen"],
        ["Tonfall", "stark emotional, viele Ausrufezeichen"],
        ["Verkauft etwas?", "Bücher und ein „Newsletter-Abo“"],
        ["Fazit", "Konto leugnet wissenschaftlichen "
         "Klimakonsens — nicht vertrauenswürdig"]])

sub(doc, "Eure Analyse des Profils aus dem digi-buch.lu")
warn(doc, "Hier das echte Profil aus eurem digi-buch.lu eintragen. "
          "Beobachtungen bitte konkret beschreiben.")
dtable(doc,
       ["Kategorie", "Eure Beobachtung"],
       [["Plattform", "[…]"],
        ["Profilname", "[…]"],
        ["Thema der Leugnung", "[…]"],
        ["„Experten“", "[…]"],
        ["FLICC-Strategien", "[…]"],
        ["Tonfall", "[…]"],
        ["Verkauft etwas?", "[…]"],
        ["Fazit (vertrauenswürdig?)", "[…]"]])


# -------------------------------------------------------------- 4.4.4
head(doc, "4.4.4", "Flacherdler oder nicht — das ist hier die Frage?")

lead(doc, "In diesem Aktivitätsteil setzt ihr euch direkt mit der "
          "Argumentation der Flacherdler auseinander und übt, sachlich "
          "und faktenbasiert zu reagieren.")

sub(doc, "Pro & Contra — die häufigsten Argumente")
dtable(doc,
       ["Argument der Flacherdler", "Wissenschaftliche Einordnung"],
       [["Die NASA fälscht alle Bilder.",
         "Vielfältige unabhängige Quellen — Satellitenbetreiber "
         "weltweit, ISS, GPS, internationaler Funkverkehr — alles "
         "passt zur Kugelform."],
        ["Mein Auge sieht keine Krümmung.",
         "Der Erdradius ist riesig (6371 km). Auf 1 km Distanz sinkt "
         "der Horizont nur etwa 8 cm. Aus großer Höhe sofort sichtbar."],
        ["Wissenschaft ist nur eine Meinung.",
         "Wissenschaft basiert auf überprüfbaren Methoden, "
         "Peer-Review und reproduzierbaren Ergebnissen."],
        ["Es gibt einen weltweiten Komplott.",
         "Ein solcher Komplott müsste Millionen Menschen einschließen "
         "(Piloten, Astronauten, alle Raumfahrtagenturen, "
         "Schulbücher) — und wäre nicht aufrechtzuerhalten."],
        ["Mondfinsternisse sind nicht erklärbar.",
         "Doch — der Schatten der Erde auf dem Mond ist immer rund. "
         "Schon Aristoteles hat das genau so beschrieben."]])

sub(doc, "Wie reagiert man sachlich in einem Gespräch?")
numbered(doc, 1, "Ruhig bleiben — nicht polemisieren.")
numbered(doc, 2, "Auf der gemeinsamen Methode bestehen: „Welche "
                 "Belege würden dich überzeugen?“")
numbered(doc, 3, "Eine konkrete Frage gleichzeitig — nicht alle "
                 "Argumente auf einmal.")
numbered(doc, 4, "Auf seriöse Quellen verweisen (Universitäten, "
                 "ESA/NASA, Fachzeitschriften).")
numbered(doc, 5, "Persönliche Beleidigungen vermeiden — sie verhärten "
                 "Positionen.")

warn(doc, "Wer im Internet öffentlich mit Leugnern diskutiert, sollte "
          "mit Bot- oder Trollantworten rechnen. Sachlichkeit "
          "überzeugt nicht immer das Gegenüber, aber oft die stillen "
          "Mitlesenden.")


# -------------------------------------------------------------- 4.4.5
head(doc, "4.4.5", "Analyse eines realen Social-Media-Profils")

lead(doc, "Recherchiert ein reales Social-Media-Profil, das "
          "wissenschaftliche Erkenntnisse leugnet — eine "
          "Klimaleugner-Seite, eine Anti-Impf-Influencerin, ein "
          "Flat-Earth-Kanal oder Ähnliches. Untersucht es mit "
          "denselben Kriterien wie in 4.4.3.")

sub(doc, "Steckbrief des gewählten Profils")
dtable(doc,
       ["Kategorie", "Eintrag"],
       [["Plattform", "[…]"],
        ["Profilname / Handle", "[…]"],
        ["Schwerpunkt-Thema der Leugnung", "[…]"],
        ["Followerzahl (gerundet)", "[…]"],
        ["Genannte „Quellen“ oder „Experten“", "[…]"],
        ["Erkennbare FLICC-Strategien", "[…]"],
        ["Tonfall (sachlich / emotional / aggressiv)", "[…]"],
        ["Werbung oder Verkauf von Produkten?", "[…]"],
        ["Gesamteindruck der Gruppe", "[…]"]])

sub(doc, "Drei konkrete Beispielposts dieses Profils")
numbered(doc, 1, "[Datum / kurzer Inhalt / erkannte FLICC-Strategie]")
numbered(doc, 2, "[Datum / kurzer Inhalt / erkannte FLICC-Strategie]")
numbered(doc, 3, "[Datum / kurzer Inhalt / erkannte FLICC-Strategie]")

sub(doc, "Gesamtfazit der Gruppe")
body(doc, "[In 3–5 Sätzen: Welche Strategien fielen am stärksten auf? "
          "Würdet ihr dieses Profil als „vertrauenswürdig“, "
          "„zweifelhaft“ oder „klar unseriös“ einstufen? Warum?]")

warn(doc, "Datenschutz beachten: keine personenbezogenen Daten von "
          "Privatpersonen sammeln. Nur öffentlich sichtbare Inhalte "
          "und Profilangaben verwenden.")


# -------------------------------------------------------------- 4.4.6
head(doc, "4.4.6", "„Und sie ist doch flach!“")

lead(doc, "Diese Aktivität dreht den berühmten Galileo-Satz „Und sie "
          "bewegt sich doch!“ um: Wer könnte heute noch behaupten, "
          "die Erde sei flach — und wie ließe sich darauf sachlich "
          "antworten?")

sub(doc, "Argumentationsleitfaden")
numbered(doc, 1, "Beginnt mit einer beobachtbaren Tatsache, die jeder "
                 "selbst prüfen kann.")
numbered(doc, 2, "Erklärt, wie sich diese Beobachtung nur mit einer "
                 "Kugelform erklären lässt.")
numbered(doc, 3, "Geht auf ein verbreitetes Gegenargument der "
                 "Flacherdler ein und entkräftet es.")
numbered(doc, 4, "Schließt mit dem Hinweis auf seriöse Belege "
                 "(Satellitenbilder, GPS, Flugrouten).")

sub(doc, "Beispieltext (Muster)")
body(doc, "Wenn ein Schiff vom Hafen aus zum Horizont fährt, "
          "verschwindet zuerst der Rumpf, dann erst die Mastspitze. "
          "Diese Beobachtung kennt jede Hafenstadt seit der Antike. "
          "Sie lässt sich nur mit einer gekrümmten Erdoberfläche "
          "erklären. Ein zweites einfaches Indiz: Flugzeuge fliegen "
          "die kürzeste Strecke zwischen zwei Orten — und diese "
          "Strecke ist auf einer Kugel ein „großer Kreis“, nicht "
          "eine gerade Linie auf einer flachen Karte. Wer den Globus "
          "durch eine flache Scheibe ersetzt, müsste alle Flugrouten "
          "und alle GPS-Berechnungen weltweit für falsch erklären. "
          "Das ist deutlich unwahrscheinlicher, als dass die Erde "
          "tatsächlich rund ist.")

sub(doc, "Eure eigene Antwort")
body(doc, "[Schreibt hier in 5–8 Sätzen eure eigene sachliche "
          "Antwort an eine Flacherdler-Person. Verwendet mindestens "
          "zwei Belege.]")

merke(doc, "Wissenschaftliche Belege werden nicht stärker, wenn man "
           "lauter wird — sondern wenn sie überprüfbar und "
           "reproduzierbar sind. Genau das ist der Unterschied zur "
           "Leugnung.")


# -------------------------------------------------------------- 4.4.8
head(doc, "4.4.8", "Weitere Wissenschaftsleugnungen")

lead(doc, "Wissenschaftsleugnung beschränkt sich nicht auf die flache "
          "Erde. In vielen Bereichen begegnen wir denselben Strategien "
          "immer wieder.")

sub(doc, "Sechs verbreitete Felder der Leugnung")
dtable(doc,
       ["Bereich", "Wissenschaftlicher Konsens",
        "Behauptung der Leugner", "Mögliche Motive"],
       [["Klimawandel",
         "Erde erwärmt sich seit Mitte des 20. Jh. messbar; "
         "Hauptursache: menschliche CO₂-Emissionen.",
         "„Klima ändert sich immer“, „die Sonne ist schuld“",
         "Wirtschaftsinteressen (fossile Industrie), politische "
         "Ideologie"],
        ["Impfungen",
         "Hochwirksam und sicher; haben Pocken ausgerottet und "
         "Masern stark zurückgedrängt.",
         "„Impfungen verursachen Autismus“, „Pharmakomplott“",
         "Alternativmedizin, Vertrauensverlust gegenüber Behörden"],
        ["Evolution",
         "Empirisch sehr gut belegt — Grundlage der modernen "
         "Biologie.",
         "Schöpfung in sechs Tagen",
         "religiös begründet"],
        ["HIV / AIDS",
         "HIV verursacht AIDS; antiretrovirale Therapie wirkt sehr "
         "gut.",
         "„HIV gibt es nicht“ oder „andere Ursachen“",
         "politisch (z. B. Südafrika unter Mbeki), pseudomedizinisch"],
        ["5G / Mobilfunk",
         "Innerhalb der zugelassenen Grenzwerte keine nachgewiesene "
         "Schädigung.",
         "„5G macht krank“, „verursacht Corona“",
         "Verschwörungserzählungen, Esoterik"],
        ["Mondlandung 1969",
         "Hat stattgefunden; vielfach unabhängig belegt — "
         "Mondreflektoren werden bis heute genutzt.",
         "„Im Filmstudio gedreht“",
         "Misstrauen gegenüber Staat, USA-Skepsis"]])

sub(doc, "Was alle Felder gemeinsam haben")
bullet(doc, "Berufung auf wenige „abweichende“ Stimmen, oft ohne "
            "echte Fachexpertise.")
bullet(doc, "Forderung nach 100 %iger Sicherheit, die die "
            "Wissenschaft nie liefern kann.")
bullet(doc, "Rosinenpickerei — einzelne Studien werden überbetont, "
            "der Konsens ignoriert.")
bullet(doc, "Erzählung eines großen Komplotts der „etablierten“ "
            "Wissenschaft.")
bullet(doc, "Starke emotionale Sprache, oft mit Angst- oder "
            "Wut-Triggern.")

tip(doc, "Wer in einer Online-Diskussion eines dieser Muster erkennt, "
         "kann auf das FLICC-Modell verweisen. Das verschiebt das "
         "Gespräch von der einzelnen Behauptung auf die "
         "Argumentations­strategie.")


# -------------------------------------------------------------- Fazit
head(doc, "", "Fazit und persönliche Reflexion")

body(doc, "Wissenschaftsleugnung ist mehr als „eine andere Meinung“. "
          "Sie verwendet wiederkehrende Strategien, die in ganz "
          "unterschiedlichen Themen vorkommen — von der flachen Erde "
          "bis zur Klimaleugnung. Wer diese Muster kennt, erkennt sie "
          "auch in neuen Debatten und lässt sich nicht so leicht "
          "verunsichern.")
body(doc, "Das Gegengift heißt nicht „blindes Vertrauen“, sondern "
          "wissenschaftliche Bildung: zu verstehen, wie Forschende zu "
          "Ergebnissen kommen, warum Peer-Review wichtig ist und wie "
          "sich Konsens und Einzelmeinung unterscheiden.")

sub(doc, "Persönliche Reflexion der Gruppe")
body(doc, "[Hier in 4–6 Sätzen ergänzen: Welche Form der "
          "Wissenschaftsleugnung war euch vor diesem Projekt am "
          "vertrautesten? Welche neuen Strategien (FLICC) habt ihr "
          "kennengelernt? Was nehmt ihr für eigene Diskussionen mit?]")


# -------------------------------------------------------------- Quellen
head(doc, "", "Quellen und nützliche Werkzeuge")

sub(doc, "Wissenschaftliche und Faktencheck-Quellen")
bullet(doc, "Klimafakten.de — Belege und Antworten zur "
            "Klimawissenschaft")
bullet(doc, "Skeptical Science — internationale Klimafakten "
            "(englisch)")
bullet(doc, "CORRECTIV — Faktencheck")
bullet(doc, "Mimikama — Aufklärung über Internet-Falschmeldungen")
bullet(doc, "dpa-Faktencheck und AFP Faktencheck")
bullet(doc, "tagesschau · Faktenfinder")

sub(doc, "Wissenschaftliche Institutionen")
bullet(doc, "IPCC — Berichte zum Klimawandel")
bullet(doc, "WHO und RKI — Gesundheit und Impfungen")
bullet(doc, "NASA, ESA, ESO — Erd- und Weltraumforschung")
bullet(doc, "nature.com / science.org — internationale "
            "Fachzeitschriften")

sub(doc, "FLICC-Modell")
bullet(doc, "John Cook (Skeptical Science) — Grundlage des "
            "FLICC-Schemas zur Erkennung von Leugner-Strategien.")

sub(doc, "Grundlage")
bullet(doc, "Unterrichtsmaterial digi-buch.lu — Themenbereich "
            "Wissenschaftsleugnung (Aktivitäten 4.4.1 bis 4.4.8)")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
style_run(p.add_run("— Ende der Projektmappe —"), size=10,
           italic=True, color=GRAY)


# ---------------------------------------------------------------- speichern
out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "wissenschaftsleugnung")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir,
                        "Vorname1Nachname1_Vorname2Nachname2_Klasse.docx")
doc.save(out_path)
print("gespeichert:", out_path)
