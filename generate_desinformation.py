# -*- coding: utf-8 -*-
"""
Generator fuer die Projektmappe "Desinformation" (Pro Badge, Digital Sciences).
Erzeugt ein sauber gestaltetes Word-Dokument in Helvetica-Schrift:
 - Titelseite mit dem Thema als Titel + Gruppenangaben
 - Inhaltsverzeichnis (automatisches Feld)
 - 7 Aktivitaeten (4.3.1, 4.3.3 - 4.3.8), jede mit Seitenumbruch
 - Blocksatz, Seitennummerierung, Kopf-/Fusszeile
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------- Farben / Schrift
FONT   = "Helvetica"
NAVY   = RGBColor(0x0B, 0x25, 0x45)
BLUE   = RGBColor(0x1B, 0x6C, 0xA8)
RED    = RGBColor(0xC0, 0x39, 0x2B)
GRAY   = RGBColor(0x5D, 0x6D, 0x7E)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

NAVYHEX = "0B2545"
BLUEHEX = "1B6CA8"
LIGHTHEX = "EAF2F8"   # helles Blau (Infobox)
TIPHEX   = "EAF6EF"   # helles Gruen (Tipp)
WARNHEX  = "FBEEEC"   # helles Rot (Achtung)
LINEHEX  = "C7D7E6"   # Tabellenlinien


# ---------------------------------------------------------------- Low-Level-Helfer
def _set(el, attr, val):
    el.set(qn(attr), val)


def style_run(run, size=11, bold=False, italic=False, color=None,
               name=FONT, spacing=None, caps=False):
    f = run.font
    f.name = name
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if color is not None:
        f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), name)
    if spacing is not None:
        sp = OxmlElement('w:spacing')
        sp.set(qn('w:val'), str(int(spacing * 20)))  # pt -> twentieths
        rpr.append(sp)
    if caps:
        c = OxmlElement('w:caps')
        c.set(qn('w:val'), 'true')
        rpr.append(c)
    return run


def run_shade(run, hexcolor):
    rpr = run._r.get_or_add_rPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    rpr.append(shd)


def para_bottom_border(p, hexcolor, size=12):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(size))
    bottom.set(qn('w:space'), '4')
    bottom.set(qn('w:color'), hexcolor)
    bdr.append(bottom)
    pPr.append(bdr)


def set_cell_bg(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def set_cell_margins(cell, top=120, start=150, bottom=120, end=150):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement('w:tcMar')
    for name, val in (('top', top), ('start', start),
                      ('bottom', bottom), ('end', end)):
        e = OxmlElement('w:' + name)
        e.set(qn('w:w'), str(val))
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    tcPr.append(mar)


def set_cell_leftbar(cell, hexcolor, sz=22):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement('w:tcBorders')
    for name in ('top', 'right', 'bottom'):
        e = OxmlElement('w:' + name)
        e.set(qn('w:val'), 'nil')
        b.append(e)
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single')
    left.set(qn('w:sz'), str(sz))
    left.set(qn('w:space'), '0')
    left.set(qn('w:color'), hexcolor)
    b.append(left)
    tcPr.append(b)


def table_full_width(table):
    tblPr = table._tbl.tblPr
    w = OxmlElement('w:tblW')
    w.set(qn('w:w'), '5000')
    w.set(qn('w:type'), 'pct')
    tblPr.append(w)


def set_table_borders(table, color=LINEHEX, size=4):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), str(size))
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), color)
        borders.append(e)
    tblPr.append(borders)


def add_field(paragraph, instr, placeholder=""):
    r = paragraph.add_run()
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = instr
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = placeholder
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
    r = p.add_run("")
    style_run(r, size=pts)
    return p


def lead(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(8)
    style_run(p.add_run(text), size=11.5, italic=True, color=GRAY)
    return p


def para(doc, text, size=11, bold=False, color=None, justify=True, space=6):
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space)
    style_run(p.add_run(text), size=size, bold=bold, color=color)
    return p


def subheading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    style_run(p.add_run(text), size=12.5, bold=True, color=BLUE)
    return p


def bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.7)
    pf.first_line_indent = Cm(-0.45)
    pf.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_run(p.add_run("▪  "), size=11, bold=True, color=BLUE)
    if bold_lead:
        style_run(p.add_run(bold_lead), size=11, bold=True, color=NAVY)
    style_run(p.add_run(text), size=11)
    return p


def numbered(doc, n, text, bold_lead=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.8)
    pf.first_line_indent = Cm(-0.8)
    pf.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_run(p.add_run("%d.  " % n), size=11, bold=True, color=BLUE)
    if bold_lead:
        style_run(p.add_run(bold_lead), size=11, bold=True, color=NAVY)
    style_run(p.add_run(text), size=11)
    return p


def callout(doc, label, text, fill, accent, label_color):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_full_width(t)
    cell = t.cell(0, 0)
    set_cell_bg(cell, fill)
    set_cell_leftbar(cell, accent)
    set_cell_margins(cell, 140, 200, 140, 170)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(0)
    style_run(p.add_run(label + "  "), size=10.5, bold=True,
              color=label_color, caps=True, spacing=0.4)
    style_run(p.add_run(text), size=10.5, color=NAVY)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def info(doc, text):
    callout(doc, "Merke", text, LIGHTHEX, BLUEHEX, BLUE)


def tip(doc, text):
    callout(doc, "Tipp", text, TIPHEX, "1E8449", RGBColor(0x1E, 0x84, 0x49))


def warn(doc, text):
    callout(doc, "Achtung", text, WARNHEX, "C0392B", RED)


def data_table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_full_width(t)
    set_table_borders(t)
    for i, h in enumerate(headers):
        c = t.cell(0, i)
        set_cell_bg(c, NAVYHEX)
        set_cell_margins(c)
        pc = c.paragraphs[0]
        pc.paragraph_format.space_after = Pt(0)
        style_run(pc.add_run(h), size=10, bold=True, color=WHITE)
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            c = cells[i]
            if ridx % 2 == 1:
                set_cell_bg(c, "F4F8FB")
            set_cell_margins(c)
            pc = c.paragraphs[0]
            pc.paragraph_format.space_after = Pt(0)
            pc.alignment = WD_ALIGN_PARAGRAPH.LEFT
            first = True
            for seg in val.split("\n"):
                if not first:
                    pc = c.add_paragraph()
                    pc.paragraph_format.space_after = Pt(0)
                style_run(pc.add_run(seg), size=9.5, color=NAVY)
                first = False
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def activity(doc, code, title, first=False):
    if not first:
        doc.add_page_break()
    tag = doc.add_paragraph()
    tag.paragraph_format.space_after = Pt(6)
    r = tag.add_run("  DESINFORMATION · PRO BADGE  ")
    style_run(r, size=8.5, bold=True, color=WHITE, spacing=0.6, caps=True)
    run_shade(r, BLUEHEX)
    h = doc.add_paragraph(style='Heading 1')
    h.paragraph_format.space_before = Pt(2)
    h.paragraph_format.space_after = Pt(10)
    h.paragraph_format.keep_with_next = True
    htext = ("%s  %s" % (code, title)) if code else title
    style_run(h.add_run(htext), size=21, bold=True, color=NAVY)
    para_bottom_border(h, BLUEHEX, size=14)


# ---------------------------------------------------------------- Dokument-Setup
doc = Document()

normal = doc.styles['Normal']
normal.font.name = FONT
normal.font.size = Pt(11)
normal.font.color.rgb = NAVY
rpr = normal.element.get_or_add_rPr()
rf = OxmlElement('w:rFonts')
for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
    rf.set(qn(a), FONT)
rpr.append(rf)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.13

h1 = doc.styles['Heading 1']
h1.font.name = FONT
h1.font.color.rgb = NAVY
h1.paragraph_format.space_before = Pt(0)

sec = doc.sections[0]
sec.page_height = Cm(29.7)
sec.page_width = Cm(21.0)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.3)
sec.right_margin = Cm(2.3)
sec.different_first_page_header_footer = True

# Kopfzeile (ab Seite 2)
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
style_run(hp.add_run("Projektmappe Desinformation — Pro Badge"),
          size=8.5, color=GRAY)
para_bottom_border(hp, LINEHEX, size=4)

# Fusszeile (ab Seite 2): Seitennummer
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
style_run(fp.add_run("Seite "), size=8.5, color=GRAY)
add_field(fp, " PAGE ", "1")
style_run(fp.add_run(" von "), size=8.5, color=GRAY)
add_field(fp, " NUMPAGES ", "1")
for r in fp.runs:
    style_run(r, size=8.5, color=GRAY)

set_update_fields(doc)

# ---------------------------------------------------------------- TITELSEITE
spacer(doc, 14)
spacer(doc, 14)
spacer(doc, 14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
style_run(p.add_run("DIGITAL SCIENCES   ·   AKTIVITÄT 4   ·   PROJEKTMAPPE"),
          size=11, bold=True, color=BLUE, spacing=2.0)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
p.paragraph_format.space_after = Pt(2)
style_run(p.add_run("DESINFORMATION"), size=46, bold=True, color=NAVY,
          spacing=1.0)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
style_run(p.add_run("Erkennen  ·  Hinterfragen  ·  Überprüfen"),
          size=14, italic=True, color=GRAY)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
rr = p.add_run("—————————")
style_run(rr, size=14, bold=True, color=BLUE)

spacer(doc, 16)
spacer(doc, 16)

# Infobox (Gruppe / Klasse)
box = doc.add_table(rows=1, cols=1)
box.alignment = WD_TABLE_ALIGNMENT.CENTER
table_full_width(box)
bc = box.cell(0, 0)
set_cell_bg(bc, LIGHTHEX)
set_cell_leftbar(bc, BLUEHEX, sz=26)
set_cell_margins(bc, 260, 320, 260, 320)


def info_line(cell, label, value, first=False):
    pp = cell.paragraphs[0] if first else cell.add_paragraph()
    pp.paragraph_format.space_after = Pt(8)
    style_run(pp.add_run(label + "   "), size=11, bold=True, color=BLUE,
              caps=True, spacing=0.5)
    style_run(pp.add_run(value), size=12.5, bold=True, color=NAVY)


info_line(bc, "Themenbereich", "Das World Wide Web, sein Netzwerk und ich!",
          first=True)
info_line(bc, "Abzeichen", "Pro Badge — Aktivität 4")
info_line(bc, "Thema", "4.3  Desinformation")
info_line(bc, "Gruppenmitglied 1", "[Vorname1 Nachname1]")
info_line(bc, "Gruppenmitglied 2", "[Vorname2 Nachname2]")
info_line(bc, "Klasse", "[Klasse]")
info_line(bc, "Schuljahr", "2025 / 2026")

spacer(doc, 16)
spacer(doc, 16)
spacer(doc, 16)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
style_run(p.add_run(
    "„Wer die Quellen nicht prüft, glaubt am Ende jede Geschichte.“"),
    size=11, italic=True, color=GRAY)

doc.add_page_break()

# ---------------------------------------------------------------- INHALTSVERZEICHNIS
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(10)
style_run(p.add_run("Inhaltsverzeichnis"), size=22, bold=True, color=NAVY)
para_bottom_border(p, BLUEHEX, size=14)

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
    style_run(r, size=11, color=NAVY)

doc.add_page_break()

# ---------------------------------------------------------------- 4.3.1
activity(doc, "4.3.1", "Einführung in das Thema", first=True)

lead(doc, "Jeden Tag erreichen uns hunderte Nachrichten – über soziale "
          "Netzwerke, Messenger-Dienste, Videoplattformen und Suchmaschinen. "
          "Doch nicht jede Information ist wahr, und nicht jede Falschmeldung "
          "entsteht aus Versehen. Wer Desinformation versteht, kann sich und "
          "andere davor schützen.")

subheading(doc, "Was bedeutet Desinformation?")
para(doc, "Desinformation bezeichnet gezielt falsche oder irreführende "
          "Informationen, die bewusst erstellt und verbreitet werden, um "
          "Menschen zu täuschen, zu manipulieren oder zu verunsichern. "
          "Entscheidend ist die Absicht: Es geht nicht um einen ehrlichen "
          "Irrtum, sondern um eine geplante Täuschung.")

subheading(doc, "Drei Begriffe, die man unterscheiden muss")
data_table(doc,
           ["Begriff", "Wahrheitsgehalt", "Absicht zu schaden", "Beispiel"],
           [["Misinformation", "falsch",
             "nein – unabsichtlich",
             "Jemand teilt eine alte Nachricht, ohne zu wissen, dass sie "
             "veraltet ist."],
            ["Desinformation", "falsch",
             "ja – absichtlich",
             "Eine erfundene „Eilmeldung“ soll vor einer Wahl "
             "Stimmung machen."],
            ["Malinformation", "(teils) wahr",
             "ja – absichtlich",
             "Echte private Daten werden veröffentlicht, um jemandem "
             "zu schaden."]])

subheading(doc, "Warum wird Desinformation verbreitet?")
bullet(doc, "Politische Stimmung beeinflussen, Wahlen oder Abstimmungen "
            "manipulieren.", "Politik:  ")
bullet(doc, "Mit Klicks, Werbung oder gefälschten Produkten Geld "
            "verdienen (Clickbait).", "Geld:  ")
bullet(doc, "Eine bestimmte Weltanschauung durchsetzen oder Gruppen "
            "gegeneinander aufbringen.", "Ideologie:  ")
bullet(doc, "Vertrauen in Medien, Wissenschaft oder Institutionen "
            "schwächen – Verunsicherung als Ziel.", "Spaltung:  ")
bullet(doc, "Aufmerksamkeit und Reichweite für die eigene Person oder "
            "Marke erzeugen.", "Aufmerksamkeit:  ")

subheading(doc, "Wo verbreitet sich Desinformation besonders schnell?")
para(doc, "Soziale Netzwerke belohnen Inhalte, die starke Gefühle "
          "auslösen – Wut, Angst oder Empörung. Algorithmen "
          "zeigen uns vor allem, was uns ohnehin gefällt. So entstehen "
          "Filterblasen und Echokammern, in denen Falschmeldungen kaum "
          "widersprochen wird und sich schnell weiterverbreitet – oft "
          "durch automatisierte Konten (Bots) oder organisierte Gruppen.")

subheading(doc, "Erscheinungsformen – woran erkennt man sie oft?")
bullet(doc, "Frei erfundene Meldungen, die wie echte Nachrichten aussehen.",
       "Fake News:  ")
bullet(doc, "Bearbeitete Fotos oder Bilder in einem falschen Zusammenhang.",
       "Bildmanipulation:  ")
bullet(doc, "Mit Künstlicher Intelligenz erzeugte gefälschte Videos "
            "oder Stimmen.", "Deepfakes:  ")
bullet(doc, "Reisserische Überschriften, die mehr versprechen, als der "
            "Text hält.", "Clickbait:  ")
bullet(doc, "Wahre Aussagen, die verkürzt oder aus dem Kontext gerissen "
            "werden.", "Halbwahrheiten:  ")

info(doc, "Desinformation ist kein Irrtum, sondern eine Absicht. Die "
          "wichtigste Schutzmaßnahme ist nicht Misstrauen gegen alles, "
          "sondern das gezielte Überprüfen von Quellen, bevor man "
          "etwas glaubt oder teilt.")

# ---------------------------------------------------------------- 4.3.3
activity(doc, "4.3.3", "Analyse der fiktiven Profile auf digi-buch.lu")

lead(doc, "In dieser Aktivität werden die vorgegebenen fiktiven Profile "
          "aus dem digi-buch.lu untersucht. Ziel ist es, typische Merkmale "
          "von Konten zu erkennen, die Desinformation verbreiten.")

subheading(doc, "So geht ihr bei der Analyse vor")
numbered(doc, 1, "Öffnet die fiktiven Profile im digi-buch.lu zum "
                 "Thema Desinformation.")
numbered(doc, 2, "Untersucht jedes Profil anhand der Kriterien in der "
                 "Checkliste unten.")
numbered(doc, 3, "Tragt eure Beobachtungen in die Analyse-Tabelle ein.")
numbered(doc, 4, "Zieht ein Fazit: Ist das Profil vertrauenswürdig, "
                 "zweifelhaft oder klar unseriös?")

subheading(doc, "Checkliste – worauf man bei einem Profil achtet")
bullet(doc, "Wirkt der Name echt? Gibt es ein Verifizierungs-Häkchen, "
            "ein Impressum, eine echte Person dahinter?", "Identität:  ")
bullet(doc, "Echtes Foto, Logo, Symbolbild oder ein KI-Gesicht? Passt das "
            "Bild zum Namen?", "Profilbild:  ")
bullet(doc, "Sehr viele Beiträge in kurzer Zeit? Immer dasselbe Thema? "
            "Nur Weiterleitungen?", "Aktivität:  ")
bullet(doc, "Werden Quellen genannt? Sind sie nachprüfbar und "
            "seriös?", "Quellen:  ")
bullet(doc, "Sachlich oder stark emotional, reisserisch, in "
            "Großbuchstaben, mit vielen Ausrufezeichen?", "Sprache:  ")
bullet(doc, "Auffällig wenige oder viele Follower? Echte Interaktion "
            "oder nur Bots?", "Reichweite:  ")

subheading(doc, "Beispiel einer Profilanalyse (Muster)")
para(doc, "Das folgende Muster zeigt, wie eine vollständige Analyse "
          "aussieht. Es dient als Vorlage für die Auswertung der "
          "echten Profile aus dem digi-buch.lu.")
data_table(doc, ["Kriterium", "Beobachtung (Muster)", "Bewertung"],
           [["Profilname", "„Real_Truth_News24“, kein echter "
             "Name, kein Impressum", "verdächtig"],
            ["Profilbild", "Stockfoto, mit Bildersuche mehrfach im Netz "
             "auffindbar", "verdächtig"],
            ["Inhalte", "ausschließlich Empörungsmeldungen, keine "
             "eigenen Recherchen", "verdächtig"],
            ["Quellen", "keine Quellenangaben oder Links zu unbekannten "
             "Seiten", "unseriös"],
            ["Sprache", "GROSSBUCHSTABEN, „Sofort teilen!!!“, "
             "starke Emotionen", "unseriös"],
            ["Fazit", "Konto verbreitet gezielt Desinformation – nicht "
             "vertrauenswürdig", "unseriös"]])

subheading(doc, "Eure Analyse der Profile aus dem digi-buch.lu")
warn(doc, "Hier die echten Profile aus eurem digi-buch.lu eintragen. "
          "Beobachtungen bitte konkret beschreiben (was genau ist zu sehen?).")
data_table(doc, ["Kriterium", "Profil 1: [Name eintragen]",
                  "Profil 2: [Name eintragen]"],
           [["Profilname / Identität", "[…]", "[…]"],
            ["Profilbild", "[…]", "[…]"],
            ["Art der Inhalte", "[…]", "[…]"],
            ["Quellenangaben", "[…]", "[…]"],
            ["Sprache / Tonfall", "[…]", "[…]"],
            ["Reichweite / Follower", "[…]", "[…]"],
            ["Fazit (vertrauenswürdig?)", "[…]", "[…]"]])

# ---------------------------------------------------------------- 4.3.4
activity(doc, "4.3.4", "Wahr oder falsch?")

lead(doc, "Im Folgenden werden häufige Aussagen rund um das Thema "
          "Desinformation geprüft. Zu jeder Aussage gibt es eine "
          "Einschätzung mit kurzer Begründung.")

data_table(doc, ["Nr.", "Aussage", "Wahr / Falsch", "Begründung"],
           [["1", "Wenn eine Nachricht oft geteilt wird, ist sie wahr.",
             "Falsch",
             "Reichweite sagt nichts über Wahrheit aus. Auch "
             "Falschmeldungen können sich rasend schnell verbreiten."],
            ["2", "Auch seriöse Medien können Fehler machen.",
             "Wahr",
             "Entscheidend ist, dass sie Fehler offen und nachvollziehbar "
             "korrigieren."],
            ["3", "Ein Foto kann nicht lügen.", "Falsch",
             "Bilder lassen sich bearbeiten, inszenieren oder in einem "
             "falschen Zusammenhang zeigen."],
            ["4", ".org-Seiten sind immer neutral und seriös.",
             "Falsch",
             "Die Endung sagt nichts über Seriosität aus – "
             "entscheidend sind Betreiber und Belege."],
            ["5", "Satire ist dasselbe wie Desinformation.", "Falsch",
             "Satire will nicht täuschen. Problematisch wird sie nur, "
             "wenn sie ohne Kontext als Fakt geteilt wird."],
            ["6", "Deepfakes betreffen nur Videos.", "Falsch",
             "Auch Stimmen, Audioaufnahmen und einzelne Bilder können "
             "gefälscht sein."],
            ["7", "Eine seriöse Quelle nennt Autor, Datum und Belege.",
             "Wahr",
             "Transparenz über Herkunft und Quellen ist ein wichtiges "
             "Qualitätsmerkmal."],
            ["8", "Emotionale Schlagzeilen in Großbuchstaben sind ein "
             "Warnsignal.", "Wahr",
             "Starke Emotionalisierung soll oft das kritische Nachdenken "
             "ausschalten."],
            ["9", "Einer vertrauten Quelle muss man nie widersprechen.",
             "Falsch",
             "Auch vertraute Quellen sollte man bei wichtigen Aussagen "
             "gegenprüfen."],
            ["10", "Echte Bilder können im falschen Zusammenhang "
             "stehen.", "Wahr",
             "Ein altes oder ortsfremdes Foto wird oft als „Beweis“ "
             "für ein anderes Ereignis ausgegeben."]])

subheading(doc, "Kurze Reflexion")
para(doc, "Die meisten Warnsignale haben eines gemeinsam: Sie zielen auf "
          "starke Gefühle und schnelles Teilen, nicht auf "
          "Nachvollziehbarkeit. Wer kurz innehält und die Quelle "
          "prüft, fällt deutlich seltener auf Desinformation "
          "herein.")

# ---------------------------------------------------------------- 4.3.5
activity(doc, "4.3.5", "Deep Fake")

lead(doc, "Deepfakes sind eine der gefährlichsten Formen moderner "
          "Desinformation, weil sie Fälschungen ermöglichen, die "
          "auf den ersten Blick täuschend echt wirken.")

subheading(doc, "Was ist ein Deepfake?")
para(doc, "Der Begriff setzt sich zusammen aus „Deep Learning“ "
          "(eine Methode der Künstlichen Intelligenz) und „Fake“ "
          "(Fälschung). Ein Deepfake ist ein mit KI erzeugtes oder "
          "verändertes Medium – ein Video, ein Bild oder eine "
          "Audioaufnahme –, in dem Personen Dinge sagen oder tun, die "
          "sie nie gesagt oder getan haben.")

subheading(doc, "Wie funktionieren Deepfakes?")
para(doc, "Eine KI wird mit sehr vielen Bildern oder Tonaufnahmen einer "
          "Person trainiert. Sie lernt deren Mimik, Stimme und Bewegungen so "
          "genau, dass sie daraus neue, künstliche Inhalte erzeugen "
          "kann. Je mehr Trainingsmaterial vorhanden ist, desto "
          "überzeugender wird die Fälschung.")

subheading(doc, "Erscheinungsformen")
bullet(doc, "Ein Gesicht wird in einem Video durch ein anderes ersetzt.",
       "Face-Swap:  ")
bullet(doc, "Lippenbewegungen werden an einen neuen, erfundenen Text "
            "angepasst.", "Lip-Sync:  ")
bullet(doc, "Eine Stimme wird geklont und sagt frei erfundene Sätze.",
       "Voice-Cloning:  ")
bullet(doc, "Vollständig erfundene Gesichter von Menschen, die es nicht "
            "gibt.", "Synthetische Bilder:  ")

subheading(doc, "Warum sind Deepfakes gefährlich?")
bullet(doc, "Rufschädigung und Mobbing durch gefälschte Aussagen "
            "oder Bilder.")
bullet(doc, "Betrug, z. B. ein gefälschter Anruf der „Chefin“, "
            "der zu einer Überweisung auffordert.")
bullet(doc, "Politische Manipulation durch erfundene Reden kurz vor Wahlen.")
bullet(doc, "Verlust von Vertrauen: Wenn alles gefälscht sein "
            "könnte, glaubt man auch echten Aufnahmen nicht mehr.")

subheading(doc, "Woran erkennt man einen Deepfake?")
data_table(doc, ["Bereich", "Verräterische Anzeichen"],
           [["Augen / Mimik", "unnatürliches oder fehlendes Blinzeln, "
             "starrer Blick"],
            ["Übergänge", "flackernde Kanten an Haaren, Ohren, "
             "Hals oder Brille"],
            ["Licht & Schatten", "Schatten passen nicht zur Lichtquelle, "
             "Hauttoene wirken seltsam"],
            ["Lippen & Ton", "Lippenbewegung und Stimme sind nicht exakt "
             "synchron"],
            ["Audio", "metallischer Klang, gleichförmige Betonung, "
             "fehlende Atemgeräusche"],
            ["Kontext", "Gibt es die Aufnahme bei seriösen Medien? "
             "Wer hat sie zuerst gepostet?"]])

tip(doc, "Bei verdächtigen Videos hilft die einfache Frage: "
         "„Würde diese Person das wirklich so sagen – und "
         "berichtet eine vertrauenswürdige Quelle darüber?“ "
         "Im Zweifel nicht teilen und melden.")

# ---------------------------------------------------------------- 4.3.6
activity(doc, "4.3.6", "Informationen auf dem Prüfstand")

lead(doc, "Bevor man eine Information glaubt oder weitergibt, sollte man sie "
          "kurz prüfen. Dafür eignet sich die Methode der "
          "W-Fragen: Sie lässt sich auf jeden Beitrag, jedes Video und "
          "jede Schlagzeile anwenden.")

subheading(doc, "Die W-Fragen zur Quellenprüfung")
data_table(doc, ["Frage", "Worauf man achtet"],
           [["Wer?", "Wer steckt hinter der Information? Gibt es einen Autor, "
             "ein Impressum, eine überprüfbare Person?"],
            ["Was?", "Welche Aussage wird gemacht? Gibt es Belege, Zahlen, "
             "Originalquellen – oder nur Behauptungen?"],
            ["Wann?", "Wie aktuell ist die Information? Wird ein altes "
             "Ereignis als neu dargestellt?"],
            ["Wo?", "Wo wurde es zuerst veröffentlicht? Originalquelle "
             "oder nur Weiterleitung?"],
            ["Warum?", "Welche Absicht steckt dahinter – informieren, "
             "überzeugen, verkaufen, manipulieren?"],
            ["Wie?", "Wie ist es formuliert – sachlich oder stark "
             "emotional, einseitig, reisserisch?"]])

subheading(doc, "Angewendetes Beispiel")
para(doc, "Schlagzeile: „SKANDAL! Wissenschaftler verschweigen DAS – "
          "jetzt teilen, bevor es gelöscht wird!“")
bullet(doc, "Kein Autor, kein Impressum, anonyme Seite.", "Wer?  ")
bullet(doc, "Keine Studie, keine Zahlen, kein Beleg – nur eine "
            "Behauptung.", "Was?  ")
bullet(doc, "Kein Datum, nicht nachprüfbar.", "Wann?  ")
bullet(doc, "Aufforderung zum sofortigen Teilen, starke Emotionen, "
            "Großbuchstaben.", "Wie?  ")
para(doc, "Ergebnis: Mehrere klare Warnsignale – die Information ist "
          "nicht vertrauenswürdig und sollte nicht geteilt werden.")

info(doc, "Eine einzelne Auffälligkeit macht eine Quelle nicht "
          "automatisch falsch. Je mehr Warnsignale jedoch "
          "zusammenkommen, desto vorsichtiger sollte man sein.")

# ---------------------------------------------------------------- 4.3.7
activity(doc, "4.3.7", "Grundlegende Methoden des Faktenchecks")

lead(doc, "Faktencheck bedeutet, eine Behauptung systematisch zu "
          "überprüfen, statt sie einfach zu glauben. Dafür "
          "gibt es einfache, bewährte Methoden.")

subheading(doc, "Die SIFT-Methode (vier Schritte)")
numbered(doc, 1, "Nicht sofort reagieren oder teilen. Erst innehalten.",
         "Stop – ")
numbered(doc, 2, "Wer steht hinter der Quelle? Ist sie bekannt und "
                 "seriös?", "Investigate – ")
numbered(doc, 3, "Berichten andere, unabhängige und seriöse "
                 "Quellen dasselbe?", "Find – ")
numbered(doc, 4, "Behauptung, Zitat oder Bild bis zum Ursprung "
                 "zurückverfolgen.", "Trace – ")

subheading(doc, "Seitwärts lesen (Lateral Reading)")
para(doc, "Statt nur die verdächtige Seite selbst zu lesen, "
          "öffnet man weitere Tabs und sucht in unabhängigen "
          "Quellen nach Informationen über den Anbieter und die "
          "Behauptung. So prüfen es auch professionelle Faktenchecker.")

subheading(doc, "Bekannte Faktencheck-Portale")
data_table(doc, ["Portal", "Schwerpunkt"],
           [["CORRECTIV · Faktencheck", "Recherchen und Faktenchecks "
             "im deutschsprachigen Raum"],
            ["Mimikama", "Aufklärung über Internet-Falschmeldungen "
             "und Hoaxes"],
            ["dpa-Faktencheck", "Faktenchecks der Deutschen "
             "Presse-Agentur"],
            ["AFP Faktencheck", "internationale und deutschsprachige "
             "Überprüfungen"],
            ["tagesschau · Faktenfinder", "Einordnung aktueller "
             "Falschmeldungen"],
            ["EUvsDisinfo", "Sammlung pro-russischer Desinformation in "
             "der EU"]])

subheading(doc, "Schritt-für-Schritt: eine Behauptung prüfen")
numbered(doc, 1, "Die Kernbehauptung in einem Satz zusammenfassen.")
numbered(doc, 2, "Schlüsselbegriffe in eine Suchmaschine eingeben.")
numbered(doc, 3, "Mehrere unabhängige, seriöse Quellen "
                 "vergleichen.")
numbered(doc, 4, "Auf Faktencheck-Portalen nach dem Thema suchen.")
numbered(doc, 5, "Bei Bildern eine Bilderrückwärtssuche "
                 "durchführen (siehe 4.3.8).")
numbered(doc, 6, "Erst dann entscheiden: glauben, verwerfen oder "
                 "weiter prüfen.")

tip(doc, "Eine Information gilt als gut abgesichert, wenn mehrere "
         "voneinander unabhängige, seriöse Quellen dasselbe "
         "berichten.")

# ---------------------------------------------------------------- 4.3.8
activity(doc, "4.3.8", "Bildquellen überprüfen")

lead(doc, "Bilder wirken wie ein Beweis – genau deshalb werden sie oft "
          "für Desinformation missbraucht. Häufig ist das Foto "
          "echt, steht aber im falschen Zusammenhang.")

subheading(doc, "Die Bilderrückwärtssuche")
para(doc, "Bei der Bilderrückwärtssuche sucht man nicht mit "
          "Wörtern, sondern mit dem Bild selbst. So findet man heraus, "
          "wo ein Bild zuerst und in welchem Zusammenhang es bereits "
          "aufgetaucht ist.")
data_table(doc, ["Werkzeug", "Nutzen"],
           [["Google Bilder / Google Lens", "weit verbreitet, findet "
             "ähnliche und ältere Treffer"],
            ["TinEye", "spezialisiert auf das Auffinden älterer "
             "Versionen eines Bildes"],
            ["Yandex Bildersuche", "oft stark bei Gesichtern und "
             "Bildausschnitten"],
            ["Bing Visual Search", "weitere unabhängige "
             "Vergleichsmöglichkeit"]])

subheading(doc, "Kontext prüfen")
bullet(doc, "Wo und wann wurde das Bild zuerst veröffentlicht?")
bullet(doc, "Passen Wetter, Jahreszeit, Sprache auf Schildern, Architektur "
            "und Kleidung zum behaupteten Ort und Zeitpunkt?")
bullet(doc, "Wird dasselbe Bild von seriösen Medien anders "
            "beschrieben?")

subheading(doc, "Hinweise auf Bildmanipulation")
bullet(doc, "Unstimmige Schatten und Spiegelungen.")
bullet(doc, "Unscharfe oder zu glatte Kanten an eingefügten Objekten.")
bullet(doc, "Sich wiederholende Muster (Hinweis auf Kopierstempel).")
bullet(doc, "Unterschiedliche Bildschärfe oder Auflösung in "
            "einzelnen Bereichen.")

subheading(doc, "KI-generierte Bilder erkennen")
bullet(doc, "Fehlerhafte Hände und Finger, seltsame Zähne oder "
            "Ohren.")
bullet(doc, "Verzerrte oder sinnlose Schrift im Bild.")
bullet(doc, "Unlogische Hintergründe, asymmetrischer Schmuck oder "
            "Brillen.")
bullet(doc, "Übertrieben glatte, makellose Haut ohne natürliche "
            "Details.")

subheading(doc, "Schritt-für-Schritt: ein Bild prüfen")
numbered(doc, 1, "Bild speichern oder Bildadresse kopieren.")
numbered(doc, 2, "In mindestens zwei Suchwerkzeugen rückwärts "
                 "suchen.")
numbered(doc, 3, "Älteste Fundstelle und ursprünglichen Kontext "
                 "bestimmen.")
numbered(doc, 4, "Mit der aktuellen Behauptung vergleichen – passt "
                 "der Kontext?")
numbered(doc, 5, "Auf Anzeichen von Bearbeitung oder KI-Erzeugung "
                 "achten.")

warn(doc, "Soziale Netzwerke entfernen oft die Metadaten (EXIF) von "
          "Bildern. Fehlende Metadaten sind daher kein Beweis für "
          "eine Fälschung – der Kontext bleibt entscheidend.")

# ---------------------------------------------------------------- FAZIT
activity(doc, "", "Fazit und persönliche Reflexion")

para(doc, "Desinformation begegnet uns täglich – in sozialen "
          "Netzwerken, in Videos und in Nachrichten. Dieses Projekt hat "
          "gezeigt, dass man Falschinformationen nicht hilflos ausgeliefert "
          "ist: Wer Quellen prüft, Bilder rückwärts sucht und "
          "auf typische Warnsignale achtet, kann Fälschungen in vielen "
          "Fällen selbst entlarven.")
para(doc, "Besonders wichtig ist die einfachste Regel von allen: erst "
          "prüfen, dann teilen. Schon ein kurzer Moment des "
          "Innehaltens verhindert, dass man Desinformation unbewusst "
          "weiterverbreitet.")

subheading(doc, "Persönliche Reflexion der Gruppe")
para(doc, "[Hier in 4–6 Sätzen ergänzen: Was war neu für "
          "euch? Welche Methode findet ihr am nützlichsten? Habt ihr "
          "selbst schon einmal eine Falschmeldung gesehen oder geteilt? "
          "Was werdet ihr in Zukunft anders machen?]")

# ---------------------------------------------------------------- QUELLEN
activity(doc, "", "Quellen und nützliche Werkzeuge")

subheading(doc, "Faktencheck-Portale")
bullet(doc, "CORRECTIV – Faktencheck")
bullet(doc, "Mimikama – Verein zur Aufklärung über "
            "Internetmissbrauch")
bullet(doc, "dpa-Faktencheck – Deutsche Presse-Agentur")
bullet(doc, "AFP Faktencheck")
bullet(doc, "tagesschau – Faktenfinder")

subheading(doc, "Werkzeuge zur Bildüberprüfung")
bullet(doc, "Google Bilder / Google Lens")
bullet(doc, "TinEye")
bullet(doc, "Yandex Bildersuche")
bullet(doc, "Bing Visual Search")

subheading(doc, "Grundlage")
bullet(doc, "Unterrichtsmaterial digi-buch.lu – Themenbereich "
            "Desinformation (Aktivitäten 4.3.1 bis 4.3.8)")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
style_run(p.add_run("— Ende der Projektmappe —"),
          size=10, italic=True, color=GRAY)

# ---------------------------------------------------------------- speichern
OUT = "Vorname1Nachname1_Vorname2Nachname2_Klasse.docx"
doc.save(OUT)
print("gespeichert:", OUT)
