# -*- coding: utf-8 -*-
"""
PDF-Generator fuer die Projektmappe "Wissenschaftsleugnung"
(Pro Badge, Digital Sciences). Editorial-Layout (Bernstein + Tinte),
deutlich abweichend vom Desinformation-Dokument.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame,
                                Paragraph, Spacer, PageBreak, Table,
                                TableStyle, KeepTogether, HRFlowable,
                                Flowable)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfgen import canvas

# ---------------------------------------------------------------- Farben
INK = HexColor('#1A1D29')
AMBER = HexColor('#E67E22')
DEEP = HexColor('#6E2C00')
TEAL = HexColor('#16A085')
RED = HexColor('#C0392B')
CREAM = HexColor('#FFF7EC')
MIST = HexColor('#F2F4F7')
RULE = HexColor('#D9DEE5')
GRAY = HexColor('#6E7681')

PW, PH = A4
ML = MR = 26 * mm    # weiter eingerueckt als Desinformation-Layout
MT = 24 * mm
MB = 22 * mm
CW = PW - ML - MR


# ---------------------------------------------------------------- Stile
def S(name, **kw):
    base = dict(fontName='Helvetica', fontSize=11, leading=16,
                textColor=INK, spaceAfter=6)
    base.update(kw)
    return ParagraphStyle(name, **base)


st_body = S('body', alignment=TA_JUSTIFY)
st_lead = S('lead', fontName='Helvetica-Oblique', fontSize=12,
             textColor=GRAY, alignment=TA_JUSTIFY,
             spaceAfter=12, leading=18)
st_sub = S('sub', fontName='Helvetica-Bold', fontSize=9.5,
            textColor=AMBER, spaceBefore=14, spaceAfter=4,
            keepWithNext=1, leading=13)
st_bul = S('bul', alignment=TA_JUSTIFY, leftIndent=14, firstLineIndent=-14,
            spaceAfter=4, leading=15)
st_num = S('num', alignment=TA_JUSTIFY, leftIndent=22, firstLineIndent=-22,
            spaceAfter=4, leading=15)
st_cellh = S('cellh', fontSize=9, leading=12, spaceAfter=0,
              fontName='Helvetica-Bold', textColor=AMBER)
st_cell = S('cell', fontSize=10, leading=13.5, spaceAfter=0)
st_codebig = ParagraphStyle('codebig', fontName='Helvetica-Bold',
                            fontSize=44, textColor=AMBER, leading=46,
                            alignment=TA_LEFT)
st_titlebig = ParagraphStyle('titlebig', fontName='Helvetica-Bold',
                              fontSize=22, textColor=INK, leading=26)
st_callout = S('callout', fontSize=10.5, alignment=TA_JUSTIFY,
                leading=15, spaceAfter=0)
st_callbl = ParagraphStyle('callbl', fontName='Helvetica-Bold',
                            fontSize=9, textColor=AMBER, spaceAfter=2,
                            leading=12)

# Titelseite
st_eye = ParagraphStyle('eye', fontName='Helvetica-Bold', fontSize=10,
                         textColor=AMBER, leading=14)
st_huge = ParagraphStyle('huge', fontName='Helvetica-Bold', fontSize=98,
                          textColor=AMBER, leading=98)
st_titlestack = ParagraphStyle('tstack', fontName='Helvetica-Bold',
                                fontSize=44, textColor=INK, leading=48)
st_subtitle = ParagraphStyle('sub2', fontName='Helvetica-Oblique',
                              fontSize=13, textColor=GRAY, leading=18)
st_iblabel = ParagraphStyle('ibl', fontName='Helvetica-Bold', fontSize=8,
                             textColor=AMBER, leading=12)
st_ivalue = ParagraphStyle('iv', fontName='Helvetica', fontSize=11.5,
                            textColor=INK, leading=16)
st_quote2 = ParagraphStyle('q2', fontName='Helvetica-Oblique',
                            fontSize=11, textColor=GRAY, leading=15)

# TOC
st_tocrow = ParagraphStyle('toc0', fontName='Helvetica', fontSize=11.5,
                            textColor=INK, leading=20, leftIndent=0)


# ---------------------------------------------------------------- TOC-Mark
class TOCMark(Flowable):
    """Unsichtbarer Marker, der nach dem Platzieren einen TOC-Eintrag
    auslöst — damit erscheinen Section-Header auch im Inhalt, wenn das
    Heading selbst in einer Tabelle gerendert wird."""
    def __init__(self, text):
        Flowable.__init__(self)
        self.text = text

    def wrap(self, *a):
        return (0, 0)

    def draw(self):
        pass


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


# ---------------------------------------------------------------- Bausteine
story = []


def head(code, title):
    text = ("%s  %s" % (code, title)) if code else title
    story.append(TOCMark(text))
    if not code:
        story.append(Paragraph(_esc(title), st_titlebig))
        story.append(HRFlowable(width="100%", thickness=2.2, color=AMBER,
                                spaceBefore=6, spaceAfter=14))
        return
    left = Paragraph(code, st_codebig)
    right = Paragraph(_esc(title), st_titlebig)
    t = Table([[left, right]],
               colWidths=[CW * 0.30, CW * 0.70])
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LINEAFTER', (0, 0), (0, 0), 3, AMBER),
        ('LEFTPADDING', (0, 0), (0, 0), 0),
        ('RIGHTPADDING', (0, 0), (0, 0), 14),
        ('LEFTPADDING', (1, 0), (1, 0), 18),
        ('RIGHTPADDING', (1, 0), (1, 0), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(KeepTogether([t]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=RULE,
                            spaceBefore=14, spaceAfter=14))


def lead(t):
    story.append(Paragraph(t, st_lead))


def body(t):
    story.append(Paragraph(t, st_body))


def sub(t):
    # uppercase, letterspaced
    p = '<font face="Helvetica-Bold"><b>&#9642;&nbsp;&nbsp;%s</b></font>' \
        % t.upper()
    story.append(Paragraph(p, st_sub))


def bullet(t, lead_txt=None):
    pre = '<font color="%s"><b>—</b></font>&nbsp;&nbsp;&nbsp;' \
        % AMBER.hexval()
    if lead_txt:
        pre += '<b>%s</b>' % lead_txt
    story.append(Paragraph(pre + t, st_bul))


def numbered(n, t, lead_txt=None):
    pre = '<font color="%s"><b>%02d</b></font>&nbsp;&nbsp;&nbsp;' \
        % (AMBER.hexval(), n)
    if lead_txt:
        pre += '<b>%s</b>' % lead_txt
    story.append(Paragraph(pre + t, st_num))


def callout(label, text, color):
    inner = Paragraph(text, st_callout)
    bar = Table([[Paragraph(
        '<b><font color="%s">%s</font></b>' % (color.hexval(),
                                                label.upper()),
        st_callbl)], [inner]], colWidths=[CW])
    bar.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (-1, 0), 1.2, color),
        ('LINEBELOW', (0, 1), (-1, 1), 1.2, color),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (0, 0), 8),
        ('BOTTOMPADDING', (0, 0), (0, 0), 2),
        ('TOPPADDING', (0, 1), (0, 1), 0),
        ('BOTTOMPADDING', (0, 1), (0, 1), 10),
    ]))
    story.append(KeepTogether([Spacer(1, 4), bar, Spacer(1, 8)]))


def merke(t):
    callout("Kernidee", t, AMBER)


def tip(t):
    callout("Tipp", t, TEAL)


def warn(t):
    callout("Achtung", t, RED)


def dtable(headers, rows, weights):
    total = float(sum(weights))
    colw = [CW * w / total for w in weights]
    data = [[Paragraph(_esc(h).upper(), st_cellh) for h in headers]]
    for r in rows:
        data.append([Paragraph(_esc(c).replace("\n", "<br/>"), st_cell)
                     for c in r])
    t = Table(data, colWidths=colw, repeatRows=1)
    style = [
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LINEBELOW', (0, 0), (-1, 0), 1.6, AMBER),
        ('LINEBELOW', (0, 1), (-1, -2), 0.4, RULE),
        ('LINEBELOW', (0, -1), (-1, -1), 0.4, RULE),
    ]
    t.setStyle(TableStyle(style))
    story.append(Spacer(1, 2))
    story.append(t)
    story.append(Spacer(1, 10))


# ---------------------------------------------------------------- TITELSEITE
story.append(Paragraph(
    "DIGITAL&nbsp;SCIENCES  &nbsp;&nbsp;&middot;&nbsp;&nbsp; "
    "PRO&nbsp;BADGE  &nbsp;&nbsp;&middot;&nbsp;&nbsp; AKTIVITÄT&nbsp;4",
    st_eye))
story.append(Spacer(1, 18))
story.append(Paragraph("4.4", st_huge))
story.append(Spacer(1, 8))
story.append(Paragraph("WISSENSCHAFTS", st_titlestack))
story.append(Paragraph("LEUGNUNG", st_titlestack))
story.append(Spacer(1, 14))
story.append(HRFlowable(width="38%", thickness=4, color=AMBER,
                         spaceBefore=2, spaceAfter=14, hAlign='LEFT'))
story.append(Paragraph(
    "Erkennen, wo Behauptungen aufhören und Wissenschaft beginnt.",
    st_subtitle))
story.append(Spacer(1, 38))

_info = [
    ("THEMENBEREICH",
     "Das World Wide Web, sein Netzwerk und ich!"),
    ("ABZEICHEN", "Pro Badge — Aktivität 4"),
    ("THEMA", "4.4  Wissenschaftsleugnung"),
    ("GRUPPENMITGLIED 1", "[Vorname1 Nachname1]"),
    ("GRUPPENMITGLIED 2", "[Vorname2 Nachname2]"),
    ("KLASSE", "[Klasse]"),
    ("SCHULJAHR", "2025 / 2026"),
]
_rows = [[Paragraph(k, st_iblabel), Paragraph(v, st_ivalue)]
         for k, v in _info]
itab = Table(_rows, colWidths=[CW * 0.32, CW * 0.68])
_st = [
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ('TOPPADDING', (0, 0), (-1, -1), 8),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
]
for i in range(len(_rows)):
    _st.append(('LINEBELOW', (0, i), (-1, i), 0.4, RULE))
_st.append(('LINEABOVE', (0, 0), (-1, 0), 0.4, RULE))
itab.setStyle(TableStyle(_st))
story.append(itab)
story.append(Spacer(1, 30))
story.append(Paragraph(
    "„Eppur si muove.“  — Galileo Galilei", st_quote2))
story.append(PageBreak())

# ---------------------------------------------------------------- INHALT
story.append(Paragraph(
    '<font face="Helvetica-Bold">'
    '<b>I N H A L T</b></font>',
    ParagraphStyle('itopt', fontName='Helvetica-Bold', fontSize=14,
                   textColor=AMBER, leading=18, spaceAfter=4)))
story.append(HRFlowable(width="100%", thickness=2, color=AMBER,
                         spaceBefore=2, spaceAfter=14))
story.append(Paragraph(
    "<i>Beim Erstellen werden die Seitenzahlen automatisch "
    "eingefügt.</i>",
    S('hint', fontName='Helvetica-Oblique', fontSize=9.5, textColor=GRAY,
      spaceAfter=14)))
toc = TableOfContents()
toc.dotsMinLevel = 0
toc.levelStyles = [st_tocrow]
story.append(toc)
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.1
head("4.4.1", "Einführung in das Thema")
lead("Wissenschaft lebt vom Zweifel. Ein guter Forscher prüft, "
     "hinterfragt und überprüft. Wissenschaftsleugnung tut das "
     "Gegenteil: Sie verwirft erwiesene Erkenntnisse nicht trotz, "
     "sondern wegen der Beweise.")

sub("Was bedeutet Wissenschaftsleugnung?")
body("Wissenschaftsleugnung bezeichnet das systematische Bestreiten "
     "oder Verzerren wissenschaftlicher Erkenntnisse, obwohl es einen "
     "breiten Konsens unter Fachleuten und stichhaltige Belege gibt. "
     "Sie ist nicht dasselbe wie gesunde Skepsis, sondern ihr "
     "Gegenstück.")

sub("Skepsis ist nicht Leugnung")
dtable(["Wissenschaftliche Skepsis", "Wissenschaftsleugnung"],
       [["Fragt: „Wie wissen wir das?“",
         "Sagt: „Das stimmt nicht, egal was die Belege zeigen.“"],
        ["Lässt sich von guten Belegen überzeugen.",
         "Lässt sich von Belegen nicht überzeugen."],
        ["Verändert die eigene Meinung bei neuen Daten.",
         "Hält an der Meinung trotz neuer Daten fest."],
        ["Nutzt anerkannte Methoden (Studien, Peer-Review).",
         "Beruft sich auf Pseudo-Experten und Anekdoten."]],
       [50, 50])

sub("FLICC — fünf typische Strategien")
bullet("Personen ohne echte Fachexpertise oder mit "
       "Interessenkonflikten werden als „Experten“ präsentiert.",
       "Fake Experts (Pseudo-Experten):  ")
bullet("Falsche Schlüsse — Strohmann, Ad hominem, falsche Analogien.",
       "Logical Fallacies (Denkfehler):  ")
bullet("100&nbsp;%ige Sicherheit fordern, die die Wissenschaft "
       "nie liefern kann.",
       "Impossible Expectations:  ")
bullet("Einzelne Studien oder Daten werden aus dem Kontext gerissen, "
       "der Gesamt-Konsens ausgeblendet.",
       "Cherry Picking (Rosinenpickerei):  ")
bullet("Wissenschaft wird als großer „Schwindel“ eines unsichtbaren "
       "Komplotts dargestellt.",
       "Conspiracy Theories:  ")

sub("Klassische Felder der Leugnung")
bullet("Klimawandel — der weltweite Konsens wird bestritten.")
bullet("Impfungen — bewährte Schutzmaßnahmen werden in Frage gestellt.")
bullet("Evolution — durch Schöpfungsmythen ersetzt.")
bullet("Form der Erde — die „Flat-Earth“-Bewegung leugnet die "
       "Kugelgestalt.")
bullet("HIV/AIDS, 5G-Mobilfunk, Mondlandung 1969 — weitere klassische "
       "Beispiele.")

sub("Warum ist das gefährlich?")
body("Wer wissenschaftliche Erkenntnisse leugnet, gefährdet die eigene "
     "und fremde Gesundheit (z. B. beim Thema Impfungen), verzögert "
     "wichtige politische Entscheidungen (z. B. Klimaschutz) und "
     "schwächt das Vertrauen in Bildung und Wissenschaft insgesamt.")

merke("Wissenschaftliche Erkenntnisse sind nicht „eine Meinung unter "
      "vielen“. Sie sind das Ergebnis systematischer Forschung, "
      "gegenseitiger Prüfung und langer Erfahrung.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.2
head("4.4.2", "Videobeweis für die Theorie der flachen Erde")
lead("In dieser Aktivität wird das im Unterricht gesehene Video "
     "analysiert. Ziel ist es, die Argumente der Flacherdler genau zu "
     "erfassen und mit wissenschaftlichem Wissen zu vergleichen.")

sub("Beobachtungsraster zum Video")
numbered(1, "Welche Hauptbehauptung wird im Video aufgestellt?")
numbered(2, "Welche „Beweise“ werden vorgeführt?")
numbered(3, "Wer kommt als „Experte“ zu Wort? Welche Qualifikation "
            "hat diese Person?")
numbered(4, "Welche Argumente klingen auf den ersten Blick logisch?")
numbered(5, "Wo erkennt ihr FLICC-Strategien?")

sub("Typische Flacherdler-Behauptungen und ihre Entkräftung")
dtable(["Behauptung im Video", "„Beweis“ der Flacherdler",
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
         "nicht gespürt. Der Coriolis-Effekt und das Foucault-Pendel "
         "beweisen die Rotation messbar."],
        ["Der Horizont bleibt immer auf Augenhöhe.",
         "Persönliche Beobachtung.",
         "Stimmt nur in geringer Höhe. Vom Flugzeug aus sinkt der "
         "Horizont sichtbar unter die Augenhöhe."]],
       [22, 28, 50])

sub("Eure Notizen aus dem Video")
body("[Hier eure konkreten Beobachtungen aus dem Unterrichtsvideo "
     "eintragen: Welche Argumente fielen euch am stärksten auf? Habt "
     "ihr eines davon vorher schon im Internet gesehen? Wo seht ihr "
     "FLICC-Strategien?]")

tip("Bei einer Behauptung gegen den wissenschaftlichen Konsens lohnt "
    "sich die Frage: Wer hätte ein Interesse, daran zu glauben — und "
    "welches große Bild müsste „falsch“ sein, damit die Behauptung "
    "stimmt?")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.3
head("4.4.3", "Analyse des fiktiven Profils auf digi-buch.lu")
lead("In dieser Aktivität wird das vorgegebene fiktive Profil aus dem "
     "digi-buch.lu untersucht. Ziel ist es, die typischen Muster eines "
     "Kontos zu erkennen, das wissenschaftliche Erkenntnisse leugnet.")

sub("Checkliste — worauf bei einem Leugner-Profil achten?")
bullet("Klima, Impfungen, Erdform, Evolution, 5G — was wird konkret "
       "bestritten?", "Thema der Leugnung:  ")
bullet("Werden Personen ohne Fachexpertise als „Experten“ "
       "präsentiert?", "Pseudo-Experten:  ")
bullet("Welche der fünf FLICC-Strategien sind erkennbar?",
       "FLICC-Muster:  ")
bullet("Wird auf einen großen „Komplott“ der Wissenschaft "
       "verwiesen?", "Verschwörung:  ")
bullet("Werden seriöse Studien zitiert — oder nur Anekdoten und "
       "Einzelbeispiele?", "Belege:  ")
bullet("Sachlich, emotional, aggressiv? Großbuchstaben und "
       "Ausrufezeichen?", "Tonfall:  ")
bullet("Werden Produkte, Bücher oder Kurse verkauft?",
       "Wirtschaftliches Interesse:  ")

sub("Beispielhafte Analyse (Muster)")
dtable(["Kategorie", "Beobachtung (Muster)"],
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
         "Klimakonsens — nicht vertrauenswürdig"]],
       [30, 70])

sub("Eure Analyse des Profils aus dem digi-buch.lu")
warn("Hier das echte Profil aus eurem digi-buch.lu eintragen. "
     "Beobachtungen bitte konkret beschreiben.")
dtable(["Kategorie", "Eure Beobachtung"],
       [["Plattform", "[…]"],
        ["Profilname", "[…]"],
        ["Thema der Leugnung", "[…]"],
        ["„Experten“", "[…]"],
        ["FLICC-Strategien", "[…]"],
        ["Tonfall", "[…]"],
        ["Verkauft etwas?", "[…]"],
        ["Fazit (vertrauenswürdig?)", "[…]"]],
       [30, 70])
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.4
head("4.4.4", "Flacherdler oder nicht — das ist hier die Frage?")
lead("In diesem Aktivitätsteil setzt ihr euch direkt mit der "
     "Argumentation der Flacherdler auseinander und übt, sachlich und "
     "faktenbasiert zu reagieren.")

sub("Pro & Contra — die häufigsten Argumente")
dtable(["Argument der Flacherdler", "Wissenschaftliche Einordnung"],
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
         "Schon Aristoteles hat das genau so beschrieben."]],
       [40, 60])

sub("Wie reagiert man sachlich in einem Gespräch?")
numbered(1, "Ruhig bleiben — nicht polemisieren.")
numbered(2, "Auf der gemeinsamen Methode bestehen: „Welche Belege "
            "würden dich überzeugen?“")
numbered(3, "Eine konkrete Frage gleichzeitig — nicht alle Argumente "
            "auf einmal.")
numbered(4, "Auf seriöse Quellen verweisen (Universitäten, ESA/NASA, "
            "Fachzeitschriften).")
numbered(5, "Persönliche Beleidigungen vermeiden — sie verhärten "
            "Positionen.")

warn("Wer im Internet öffentlich mit Leugnern diskutiert, sollte mit "
     "Bot- oder Trollantworten rechnen. Sachlichkeit überzeugt nicht "
     "immer das Gegenüber, aber oft die stillen Mitlesenden.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.5
head("4.4.5", "Analyse eines realen Social-Media-Profils")
lead("Recherchiert ein reales Social-Media-Profil, das wissenschaftliche "
     "Erkenntnisse leugnet — eine Klimaleugner-Seite, eine "
     "Anti-Impf-Influencerin, ein Flat-Earth-Kanal oder Ähnliches. "
     "Untersucht es mit denselben Kriterien wie in 4.4.3.")

sub("Steckbrief des gewählten Profils")
dtable(["Kategorie", "Eintrag"],
       [["Plattform", "[…]"],
        ["Profilname / Handle", "[…]"],
        ["Schwerpunkt-Thema der Leugnung", "[…]"],
        ["Followerzahl (gerundet)", "[…]"],
        ["Genannte „Quellen“ oder „Experten“", "[…]"],
        ["Erkennbare FLICC-Strategien", "[…]"],
        ["Tonfall (sachlich / emotional / aggressiv)", "[…]"],
        ["Werbung oder Verkauf von Produkten?", "[…]"],
        ["Gesamteindruck der Gruppe", "[…]"]],
       [40, 60])

sub("Drei konkrete Beispielposts dieses Profils")
numbered(1, "[Datum / kurzer Inhalt / erkannte FLICC-Strategie]")
numbered(2, "[Datum / kurzer Inhalt / erkannte FLICC-Strategie]")
numbered(3, "[Datum / kurzer Inhalt / erkannte FLICC-Strategie]")

sub("Gesamtfazit der Gruppe")
body("[In 3–5 Sätzen: Welche Strategien fielen am stärksten auf? "
     "Würdet ihr dieses Profil als „vertrauenswürdig“, „zweifelhaft“ "
     "oder „klar unseriös“ einstufen? Warum?]")

warn("Datenschutz beachten: keine personenbezogenen Daten von "
     "Privatpersonen sammeln. Nur öffentlich sichtbare Inhalte und "
     "Profilangaben verwenden.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.6
head("4.4.6", "„Und sie ist doch flach!“")
lead("Diese Aktivität dreht den berühmten Galileo-Satz „Und sie bewegt "
     "sich doch!“ um: Wer könnte heute noch behaupten, die Erde sei "
     "flach — und wie ließe sich darauf sachlich antworten?")

sub("Argumentationsleitfaden")
numbered(1, "Beginnt mit einer beobachtbaren Tatsache, die jeder "
            "selbst prüfen kann.")
numbered(2, "Erklärt, wie sich diese Beobachtung nur mit einer "
            "Kugelform erklären lässt.")
numbered(3, "Geht auf ein verbreitetes Gegenargument der Flacherdler "
            "ein und entkräftet es.")
numbered(4, "Schließt mit dem Hinweis auf seriöse Belege "
            "(Satellitenbilder, GPS, Flugrouten).")

sub("Beispieltext (Muster)")
body("Wenn ein Schiff vom Hafen aus zum Horizont fährt, verschwindet "
     "zuerst der Rumpf, dann erst die Mastspitze. Diese Beobachtung "
     "kennt jede Hafenstadt seit der Antike. Sie lässt sich nur mit "
     "einer gekrümmten Erdoberfläche erklären. Ein zweites einfaches "
     "Indiz: Flugzeuge fliegen die kürzeste Strecke zwischen zwei "
     "Orten — und diese Strecke ist auf einer Kugel ein „großer "
     "Kreis“, nicht eine gerade Linie auf einer flachen Karte. Wer "
     "den Globus durch eine flache Scheibe ersetzt, müsste alle "
     "Flugrouten und alle GPS-Berechnungen weltweit für falsch "
     "erklären. Das ist deutlich unwahrscheinlicher, als dass die "
     "Erde tatsächlich rund ist.")

sub("Eure eigene Antwort")
body("[Schreibt hier in 5–8 Sätzen eure eigene sachliche Antwort an "
     "eine Flacherdler-Person. Verwendet mindestens zwei Belege.]")

merke("Wissenschaftliche Belege werden nicht stärker, wenn man "
      "lauter wird — sondern wenn sie überprüfbar und reproduzierbar "
      "sind. Genau das ist der Unterschied zur Leugnung.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.4.8
head("4.4.8", "Weitere Wissenschaftsleugnungen")
lead("Wissenschaftsleugnung beschränkt sich nicht auf die flache Erde. "
     "In vielen Bereichen begegnen wir denselben Strategien immer "
     "wieder.")

sub("Sechs verbreitete Felder der Leugnung")
dtable(["Bereich", "Wissenschaftlicher Konsens",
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
         "Misstrauen gegenüber Staat, USA-Skepsis"]],
       [18, 32, 24, 26])

sub("Was alle Felder gemeinsam haben")
bullet("Berufung auf wenige „abweichende“ Stimmen, oft ohne echte "
       "Fachexpertise.")
bullet("Forderung nach 100&nbsp;%iger Sicherheit, die die Wissenschaft "
       "nie liefern kann.")
bullet("Rosinenpickerei — einzelne Studien werden überbetont, der "
       "Konsens ignoriert.")
bullet("Erzählung eines großen Komplotts der „etablierten“ "
       "Wissenschaft.")
bullet("Starke emotionale Sprache, oft mit Angst- oder "
       "Wut-Triggern.")

tip("Wer in einer Online-Diskussion eines dieser Muster erkennt, "
    "kann auf das FLICC-Modell verweisen. Das verschiebt das Gespräch "
    "von der einzelnen Behauptung auf die Argumentations­strategie.")
story.append(PageBreak())

# ---------------------------------------------------------------- Fazit
head("", "Fazit und persönliche Reflexion")
body("Wissenschaftsleugnung ist mehr als „eine andere Meinung“. Sie "
     "verwendet wiederkehrende Strategien, die in ganz "
     "unterschiedlichen Themen vorkommen — von der flachen Erde bis "
     "zur Klimaleugnung. Wer diese Muster kennt, erkennt sie auch in "
     "neuen Debatten und lässt sich nicht so leicht verunsichern.")
body("Das Gegengift heißt nicht „blindes Vertrauen“, sondern "
     "wissenschaftliche Bildung: zu verstehen, wie Forschende zu "
     "Ergebnissen kommen, warum Peer-Review wichtig ist und wie sich "
     "Konsens und Einzelmeinung unterscheiden.")

sub("Persönliche Reflexion der Gruppe")
body("[Hier in 4–6 Sätzen ergänzen: Welche Form der "
     "Wissenschaftsleugnung war euch vor diesem Projekt am "
     "vertrautesten? Welche neuen Strategien (FLICC) habt ihr "
     "kennengelernt? Was nehmt ihr für eigene Diskussionen mit?]")
story.append(PageBreak())

# ---------------------------------------------------------------- Quellen
head("", "Quellen und nützliche Werkzeuge")
sub("Wissenschaftliche und Faktencheck-Quellen")
bullet("Klimafakten.de — Belege und Antworten zur Klimawissenschaft")
bullet("Skeptical Science — internationale Klimafakten (englisch)")
bullet("CORRECTIV — Faktencheck")
bullet("Mimikama — Aufklärung über Internet-Falschmeldungen")
bullet("dpa-Faktencheck und AFP Faktencheck")
bullet("tagesschau · Faktenfinder")

sub("Wissenschaftliche Institutionen")
bullet("IPCC — Berichte zum Klimawandel")
bullet("WHO und RKI — Gesundheit und Impfungen")
bullet("NASA, ESA, ESO — Erd- und Weltraumforschung")
bullet("nature.com / science.org — internationale Fachzeitschriften")

sub("FLICC-Modell")
bullet("John Cook (Skeptical Science) — Grundlage des "
       "FLICC-Schemas zur Erkennung von Leugner-Strategien.")

sub("Grundlage")
bullet("Unterrichtsmaterial digi-buch.lu — Themenbereich "
       "Wissenschaftsleugnung (Aktivitäten 4.4.1 bis 4.4.8)")

story.append(Spacer(1, 26))
story.append(HRFlowable(width="100%", thickness=1.2, color=AMBER,
                         spaceBefore=0, spaceAfter=10))
story.append(Paragraph("— Ende der Projektmappe —",
                        S('end', alignment=TA_CENTER,
                          fontName='Helvetica-Oblique', textColor=GRAY,
                          fontSize=10)))


# ---------------------------------------------------------------- Kopf/Fuss
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *a, **kw):
        canvas.Canvas.__init__(self, *a, **kw)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        n = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            self._draw(n)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw(self, total):
        pno = self._pageNumber
        if pno == 1:
            return  # Titelseite
        self.saveState()
        # Kopfzeile: links Theme, rechts Badge
        self.setFont('Helvetica-Bold', 8)
        self.setFillColor(AMBER)
        self.drawString(ML, PH - 15 * mm, "WISSENSCHAFTSLEUGNUNG")
        self.setFillColor(GRAY)
        self.setFont('Helvetica', 8)
        self.drawRightString(PW - MR, PH - 15 * mm, "PRO BADGE")
        self.setStrokeColor(RULE)
        self.setLineWidth(0.4)
        self.line(ML, PH - 17 * mm, PW - MR, PH - 17 * mm)
        # Fusszeile: rechts Seite X / Y in amber bold
        self.setFont('Helvetica-Bold', 9)
        self.setFillColor(AMBER)
        self.drawRightString(PW - MR, 12 * mm,
                              "%02d  /  %02d" % (pno, total))
        self.restoreState()


frame = Frame(ML, MB, CW, PH - MT - MB, id='main',
              leftPadding=0, rightPadding=0, topPadding=0,
              bottomPadding=0)
out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "wissenschaftsleugnung",
                        "Vorname1Nachname1_Vorname2Nachname2_Klasse.pdf")
os.makedirs(os.path.dirname(out_path), exist_ok=True)
doc = BaseDocTemplate(
    out_path, pagesize=A4, leftMargin=ML, rightMargin=MR,
    topMargin=MT, bottomMargin=MB,
    title="Projektmappe Wissenschaftsleugnung — Pro Badge",
    author="Digital Sciences")
doc.addPageTemplates([PageTemplate(id='main', frames=[frame])])


def after_flowable(flowable):
    if isinstance(flowable, TOCMark):
        doc.notify('TOCEntry', (0, flowable.text, doc.page))


doc.afterFlowable = after_flowable
doc.multiBuild(story, canvasmaker=NumberedCanvas)
print("PDF erstellt:", out_path)
