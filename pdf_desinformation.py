# -*- coding: utf-8 -*-
"""
PDF-Generator fuer die Projektmappe "Desinformation" (Pro Badge).
Erzeugt eine direkt oeffenbare PDF in echter Helvetica-Schrift,
gleicher Inhalt und gleiches Design wie das Word-Dokument.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame,
                                Paragraph, Spacer, PageBreak, Table,
                                TableStyle, KeepTogether, HRFlowable)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfgen import canvas

# ---------------------------------------------------------------- Farben
NAVY = HexColor('#0B2545')
BLUE = HexColor('#1B6CA8')
RED = HexColor('#C0392B')
GREEN = HexColor('#1E8449')
GRAY = HexColor('#5D6D7E')
LIGHT = HexColor('#EAF2F8')
TIPBG = HexColor('#EAF6EF')
WARNBG = HexColor('#FBEEEC')
LINE = HexColor('#C7D7E6')
ROWALT = HexColor('#F4F8FB')

PW, PH = A4
ML = MR = 23 * mm
MT = 22 * mm
MB = 20 * mm
CW = PW - ML - MR  # nutzbare Breite

# ---------------------------------------------------------------- Stile
def S(name, **kw):
    base = dict(fontName='Helvetica', fontSize=11, leading=15.5,
                textColor=NAVY, spaceAfter=6)
    base.update(kw)
    return ParagraphStyle(name, **base)

st_lead = S('lead', fontName='Helvetica-Oblique', fontSize=11.5,
            textColor=GRAY, alignment=TA_JUSTIFY, spaceAfter=8, leading=16)
st_body = S('body', alignment=TA_JUSTIFY)
st_sub = S('sub', fontName='Helvetica-Bold', fontSize=12.5, textColor=BLUE,
           spaceBefore=10, spaceAfter=3, keepWithNext=1)
st_bul = S('bul', alignment=TA_JUSTIFY, leftIndent=16, firstLineIndent=-11,
           spaceAfter=3)
st_num = S('num', alignment=TA_JUSTIFY, leftIndent=18, firstLineIndent=-18,
           spaceAfter=3)
st_act = ParagraphStyle('ActHeading', fontName='Helvetica-Bold',
                         fontSize=21, textColor=NAVY, leading=24,
                         spaceAfter=2)
st_chip = ParagraphStyle('chip', fontName='Helvetica-Bold', fontSize=8.5,
                          textColor=white, backColor=BLUE, leading=15,
                          borderPadding=(3, 5, 3, 5), spaceAfter=8,
                          alignment=TA_LEFT)
st_callout = S('callout', fontSize=10.5, alignment=TA_JUSTIFY, leading=14.5,
               spaceAfter=0, textColor=NAVY)
st_cell = S('cell', fontSize=9.5, leading=12.5, spaceAfter=0, textColor=NAVY)
st_cellh = S('cellh', fontSize=10, leading=12.5, spaceAfter=0,
             fontName='Helvetica-Bold', textColor=white)
st_eyebrow = ParagraphStyle('eye', fontName='Helvetica-Bold', fontSize=11,
                            textColor=BLUE, alignment=TA_CENTER, leading=16)
st_title = ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=44,
                           textColor=NAVY, alignment=TA_CENTER, leading=50)
st_subtitle = ParagraphStyle('subtitle', fontName='Helvetica-Oblique',
                             fontSize=14, textColor=GRAY,
                             alignment=TA_CENTER, leading=20)
st_quote = ParagraphStyle('quote', fontName='Helvetica-Oblique',
                          fontSize=11, textColor=GRAY,
                          alignment=TA_CENTER, leading=16)
st_h = ParagraphStyle('htitle', fontName='Helvetica-Bold', fontSize=22,
                       textColor=NAVY, spaceAfter=2, leading=26)

# ---------------------------------------------------------------- Bausteine
story = []


def rule(color=BLUE, w=1.4, sb=2, sa=10):
    return HRFlowable(width="100%", thickness=w, color=color,
                      spaceBefore=sb, spaceAfter=sa, lineCap='round')


def head(code, title):
    chip = Paragraph("DESINFORMATION &nbsp;·&nbsp; PRO BADGE", st_chip)
    txt = ("%s&nbsp;&nbsp;%s" % (code, title)) if code else title
    h = Paragraph(txt, st_act)
    block = KeepTogether([chip, Spacer(1, 2), h,
                          rule(BLUE, 1.6, 4, 12)])
    story.append(block)


def lead(t):
    story.append(Paragraph(t, st_lead))


def body(t):
    story.append(Paragraph(t, st_body))


def sub(t):
    story.append(Paragraph(t, st_sub))


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def bullet(t, lead_txt=None):
    pre = '<font color="#1B6CA8"><b>&#8226;</b></font>&nbsp;&nbsp;'
    if lead_txt:
        pre += '<b><font color="#0B2545">%s</font></b>' % lead_txt
    story.append(Paragraph(pre + t, st_bul))


def numbered(n, t, lead_txt=None):
    pre = '<font color="#1B6CA8"><b>%d.</b></font>&nbsp;&nbsp;' % n
    if lead_txt:
        pre += '<b><font color="#0B2545">%s</font></b>' % lead_txt
    story.append(Paragraph(pre + t, st_num))


def callout(label, text, bg, accent):
    p = Paragraph('<b><font color="%s">%s</font></b>&nbsp;&nbsp;%s'
                  % (accent.hexval(), label.upper(), text), st_callout)
    t = Table([[p]], colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEBEFORE', (0, 0), (0, -1), 3, accent),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(Spacer(1, 4))
    story.append(t)
    story.append(Spacer(1, 6))


def info(t):
    callout("Merke", t, LIGHT, BLUE)


def tip(t):
    callout("Tipp", t, TIPBG, GREEN)


def warn(t):
    callout("Achtung", t, WARNBG, RED)


def dtable(headers, rows, weights):
    total = float(sum(weights))
    colw = [CW * w / total for w in weights]
    data = [[Paragraph(_esc(h), st_cellh) for h in headers]]
    for r in rows:
        data.append([Paragraph(_esc(c).replace("\n", "<br/>"), st_cell)
                     for c in r])
    t = Table(data, colWidths=colw, repeatRows=1)
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.5, LINE),
        ('LINEBELOW', (0, 0), (-1, 0), 0.8, NAVY),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(('BACKGROUND', (0, i), (-1, i), ROWALT))
    t.setStyle(TableStyle(style))
    story.append(Spacer(1, 2))
    story.append(t)
    story.append(Spacer(1, 8))


# ---------------------------------------------------------------- Titelseite
story.append(Spacer(1, 70))
story.append(Paragraph(
    "DIGITAL SCIENCES &nbsp;&nbsp;·&nbsp;&nbsp; AKTIVITÄT 4 "
    "&nbsp;&nbsp;·&nbsp;&nbsp; PROJEKTMAPPE", st_eyebrow))
story.append(Spacer(1, 16))
story.append(Paragraph("DESINFORMATION", st_title))
story.append(Spacer(1, 10))
story.append(Paragraph("Erkennen &nbsp;·&nbsp; Hinterfragen "
                       "&nbsp;·&nbsp; Überprüfen", st_subtitle))
story.append(Spacer(1, 10))
story.append(HRFlowable(width="42%", thickness=2.2, color=BLUE,
                        spaceBefore=2, spaceAfter=2, hAlign='CENTER'))
story.append(Spacer(1, 40))

_info_rows = [
    ("THEMENBEREICH", "Das World Wide Web, sein Netzwerk und ich!"),
    ("ABZEICHEN", "Pro Badge — Aktivität 4"),
    ("THEMA", "4.3  Desinformation"),
    ("GRUPPENMITGLIED 1", "[Vorname1 Nachname1]"),
    ("GRUPPENMITGLIED 2", "[Vorname2 Nachname2]"),
    ("KLASSE", "[Klasse]"),
    ("SCHULJAHR", "2025 / 2026"),
]
_lines = "<br/>".join(
    '<b><font color="#1B6CA8" size="10">%s</font></b>&nbsp;&nbsp;&nbsp;'
    '<font size="12.5"><b>%s</b></font>' % (k, v) for k, v in _info_rows)
ibox = Table([[Paragraph(_lines, S('ib', leading=24, spaceAfter=0))]],
             colWidths=[CW])
ibox.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
    ('LINEBEFORE', (0, 0), (0, -1), 4, BLUE),
    ('LEFTPADDING', (0, 0), (-1, -1), 18),
    ('RIGHTPADDING', (0, 0), (-1, -1), 18),
    ('TOPPADDING', (0, 0), (-1, -1), 18),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 18),
]))
story.append(ibox)
story.append(Spacer(1, 48))
story.append(Paragraph("„Wer die Quellen nicht prüft, glaubt am Ende "
                       "jede Geschichte.“", st_quote))
story.append(PageBreak())

# ---------------------------------------------------------------- Inhalt
story.append(Paragraph("Inhaltsverzeichnis", st_h))
story.append(rule(BLUE, 1.6, 4, 10))
story.append(Paragraph(
    "<i>Die Seitenzahlen werden beim Erstellen automatisch "
    "eingesetzt.</i>", S('hint', fontSize=9.5, textColor=GRAY,
                          fontName='Helvetica-Oblique', spaceAfter=12)))
toc = TableOfContents()
toc.dotsMinLevel = 0
toc.levelStyles = [ParagraphStyle(
    'TOC0', fontName='Helvetica', fontSize=11.5, textColor=NAVY,
    leading=20, leftIndent=0, firstLineIndent=0, spaceBefore=4,
    endDots='.')]
story.append(toc)
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.1
head("4.3.1", "Einführung in das Thema")
lead("Jeden Tag erreichen uns hunderte Nachrichten – über soziale "
     "Netzwerke, Messenger-Dienste, Videoplattformen und Suchmaschinen. "
     "Doch nicht jede Information ist wahr, und nicht jede Falschmeldung "
     "entsteht aus Versehen. Wer Desinformation versteht, kann sich und "
     "andere davor schützen.")
sub("Was bedeutet Desinformation?")
body("Desinformation bezeichnet gezielt falsche oder irreführende "
     "Informationen, die bewusst erstellt und verbreitet werden, um "
     "Menschen zu täuschen, zu manipulieren oder zu verunsichern. "
     "Entscheidend ist die Absicht: Es geht nicht um einen ehrlichen "
     "Irrtum, sondern um eine geplante Täuschung.")
sub("Drei Begriffe, die man unterscheiden muss")
dtable(["Begriff", "Wahrheitsgehalt", "Absicht zu schaden", "Beispiel"],
       [["Misinformation", "falsch", "nein – unabsichtlich",
         "Jemand teilt eine alte Nachricht, ohne zu wissen, dass sie "
         "veraltet ist."],
        ["Desinformation", "falsch", "ja – absichtlich",
         "Eine erfundene „Eilmeldung“ soll vor einer Wahl Stimmung "
         "machen."],
        ["Malinformation", "(teils) wahr", "ja – absichtlich",
         "Echte private Daten werden veröffentlicht, um jemandem zu "
         "schaden."]], [16, 14, 18, 30])
sub("Warum wird Desinformation verbreitet?")
bullet("Politische Stimmung beeinflussen, Wahlen oder Abstimmungen "
       "manipulieren.", "Politik:&nbsp;&nbsp;")
bullet("Mit Klicks, Werbung oder gefälschten Produkten Geld verdienen "
       "(Clickbait).", "Geld:&nbsp;&nbsp;")
bullet("Eine bestimmte Weltanschauung durchsetzen oder Gruppen "
       "gegeneinander aufbringen.", "Ideologie:&nbsp;&nbsp;")
bullet("Vertrauen in Medien, Wissenschaft oder Institutionen schwächen "
       "– Verunsicherung als Ziel.", "Spaltung:&nbsp;&nbsp;")
bullet("Aufmerksamkeit und Reichweite für die eigene Person oder Marke "
       "erzeugen.", "Aufmerksamkeit:&nbsp;&nbsp;")
sub("Wo verbreitet sich Desinformation besonders schnell?")
body("Soziale Netzwerke belohnen Inhalte, die starke Gefühle auslösen "
     "– Wut, Angst oder Empörung. Algorithmen zeigen uns vor allem, was "
     "uns ohnehin gefällt. So entstehen Filterblasen und Echokammern, "
     "in denen Falschmeldungen kaum widersprochen wird und sich schnell "
     "weiterverbreitet – oft durch automatisierte Konten (Bots) oder "
     "organisierte Gruppen.")
sub("Erscheinungsformen – woran erkennt man sie oft?")
bullet("Frei erfundene Meldungen, die wie echte Nachrichten aussehen.",
       "Fake News:&nbsp;&nbsp;")
bullet("Bearbeitete Fotos oder Bilder in einem falschen Zusammenhang.",
       "Bildmanipulation:&nbsp;&nbsp;")
bullet("Mit Künstlicher Intelligenz erzeugte gefälschte Videos oder "
       "Stimmen.", "Deepfakes:&nbsp;&nbsp;")
bullet("Reisserische Überschriften, die mehr versprechen, als der Text "
       "hält.", "Clickbait:&nbsp;&nbsp;")
bullet("Wahre Aussagen, die verkürzt oder aus dem Kontext gerissen "
       "werden.", "Halbwahrheiten:&nbsp;&nbsp;")
info("Desinformation ist kein Irrtum, sondern eine Absicht. Die "
     "wichtigste Schutzmaßnahme ist nicht Misstrauen gegen alles, "
     "sondern das gezielte Überprüfen von Quellen, bevor man etwas "
     "glaubt oder teilt.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.3
head("4.3.3", "Analyse der fiktiven Profile auf digi-buch.lu")
lead("In dieser Aktivität werden die vorgegebenen fiktiven Profile aus "
     "dem digi-buch.lu untersucht. Ziel ist es, typische Merkmale von "
     "Konten zu erkennen, die Desinformation verbreiten.")
sub("So geht ihr bei der Analyse vor")
numbered(1, "Öffnet die fiktiven Profile im digi-buch.lu zum Thema "
            "Desinformation.")
numbered(2, "Untersucht jedes Profil anhand der Kriterien in der "
            "Checkliste unten.")
numbered(3, "Tragt eure Beobachtungen in die Analyse-Tabelle ein.")
numbered(4, "Zieht ein Fazit: Ist das Profil vertrauenswürdig, "
            "zweifelhaft oder klar unseriös?")
sub("Checkliste – worauf man bei einem Profil achtet")
bullet("Wirkt der Name echt? Gibt es ein Verifizierungs-Häkchen, ein "
       "Impressum, eine echte Person dahinter?", "Identität:&nbsp;&nbsp;")
bullet("Echtes Foto, Logo, Symbolbild oder ein KI-Gesicht? Passt das "
       "Bild zum Namen?", "Profilbild:&nbsp;&nbsp;")
bullet("Sehr viele Beiträge in kurzer Zeit? Immer dasselbe Thema? Nur "
       "Weiterleitungen?", "Aktivität:&nbsp;&nbsp;")
bullet("Werden Quellen genannt? Sind sie nachprüfbar und seriös?",
       "Quellen:&nbsp;&nbsp;")
bullet("Sachlich oder stark emotional, reisserisch, in Großbuchstaben, "
       "mit vielen Ausrufezeichen?", "Sprache:&nbsp;&nbsp;")
bullet("Auffällig wenige oder viele Follower? Echte Interaktion oder "
       "nur Bots?", "Reichweite:&nbsp;&nbsp;")
sub("Beispiel einer Profilanalyse (Muster)")
body("Das folgende Muster zeigt, wie eine vollständige Analyse "
     "aussieht. Es dient als Vorlage für die Auswertung der echten "
     "Profile aus dem digi-buch.lu.")
dtable(["Kriterium", "Beobachtung (Muster)", "Bewertung"],
       [["Profilname", "„Real_Truth_News24“, kein echter Name, kein "
         "Impressum", "verdächtig"],
        ["Profilbild", "Stockfoto, mit Bildersuche mehrfach im Netz "
         "auffindbar", "verdächtig"],
        ["Inhalte", "ausschließlich Empörungsmeldungen, keine eigenen "
         "Recherchen", "verdächtig"],
        ["Quellen", "keine Quellenangaben oder Links zu unbekannten "
         "Seiten", "unseriös"],
        ["Sprache", "GROSSBUCHSTABEN, „Sofort teilen!!!“, starke "
         "Emotionen", "unseriös"],
        ["Fazit", "Konto verbreitet gezielt Desinformation – nicht "
         "vertrauenswürdig", "unseriös"]], [16, 46, 14])
sub("Eure Analyse der Profile aus dem digi-buch.lu")
warn("Hier die echten Profile aus eurem digi-buch.lu eintragen. "
     "Beobachtungen bitte konkret beschreiben (was genau ist zu "
     "sehen?).")
dtable(["Kriterium", "Profil 1: [Name eintragen]",
        "Profil 2: [Name eintragen]"],
       [["Profilname / Identität", "[…]", "[…]"],
        ["Profilbild", "[…]", "[…]"],
        ["Art der Inhalte", "[…]", "[…]"],
        ["Quellenangaben", "[…]", "[…]"],
        ["Sprache / Tonfall", "[…]", "[…]"],
        ["Reichweite / Follower", "[…]", "[…]"],
        ["Fazit (vertrauenswürdig?)", "[…]", "[…]"]], [22, 24, 24])
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.4
head("4.3.4", "Wahr oder falsch?")
lead("Im Folgenden werden häufige Aussagen rund um das Thema "
     "Desinformation geprüft. Zu jeder Aussage gibt es eine "
     "Einschätzung mit kurzer Begründung.")
dtable(["Nr.", "Aussage", "Wahr / Falsch", "Begründung"],
       [["1", "Wenn eine Nachricht oft geteilt wird, ist sie wahr.",
         "Falsch", "Reichweite sagt nichts über Wahrheit aus. Auch "
         "Falschmeldungen können sich rasend schnell verbreiten."],
        ["2", "Auch seriöse Medien können Fehler machen.", "Wahr",
         "Entscheidend ist, dass sie Fehler offen und nachvollziehbar "
         "korrigieren."],
        ["3", "Ein Foto kann nicht lügen.", "Falsch",
         "Bilder lassen sich bearbeiten, inszenieren oder in einem "
         "falschen Zusammenhang zeigen."],
        ["4", ".org-Seiten sind immer neutral und seriös.", "Falsch",
         "Die Endung sagt nichts über Seriosität aus – entscheidend "
         "sind Betreiber und Belege."],
        ["5", "Satire ist dasselbe wie Desinformation.", "Falsch",
         "Satire will nicht täuschen. Problematisch wird sie nur, wenn "
         "sie ohne Kontext als Fakt geteilt wird."],
        ["6", "Deepfakes betreffen nur Videos.", "Falsch",
         "Auch Stimmen, Audioaufnahmen und einzelne Bilder können "
         "gefälscht sein."],
        ["7", "Eine seriöse Quelle nennt Autor, Datum und Belege.",
         "Wahr", "Transparenz über Herkunft und Quellen ist ein "
         "wichtiges Qualitätsmerkmal."],
        ["8", "Emotionale Schlagzeilen in Großbuchstaben sind ein "
         "Warnsignal.", "Wahr", "Starke Emotionalisierung soll oft das "
         "kritische Nachdenken ausschalten."],
        ["9", "Einer vertrauten Quelle muss man nie widersprechen.",
         "Falsch", "Auch vertraute Quellen sollte man bei wichtigen "
         "Aussagen gegenprüfen."],
        ["10", "Echte Bilder können im falschen Zusammenhang stehen.",
         "Wahr", "Ein altes oder ortsfremdes Foto wird oft als „Beweis“ "
         "für ein anderes Ereignis ausgegeben."]], [6, 34, 13, 38])
sub("Kurze Reflexion")
body("Die meisten Warnsignale haben eines gemeinsam: Sie zielen auf "
     "starke Gefühle und schnelles Teilen, nicht auf "
     "Nachvollziehbarkeit. Wer kurz innehält und die Quelle prüft, "
     "fällt deutlich seltener auf Desinformation herein.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.5
head("4.3.5", "Deep Fake")
lead("Deepfakes sind eine der gefährlichsten Formen moderner "
     "Desinformation, weil sie Fälschungen ermöglichen, die auf den "
     "ersten Blick täuschend echt wirken.")
sub("Was ist ein Deepfake?")
body("Der Begriff setzt sich zusammen aus „Deep Learning“ (eine "
     "Methode der Künstlichen Intelligenz) und „Fake“ (Fälschung). "
     "Ein Deepfake ist ein mit KI erzeugtes oder verändertes Medium "
     "– ein Video, ein Bild oder eine Audioaufnahme –, in dem Personen "
     "Dinge sagen oder tun, die sie nie gesagt oder getan haben.")
sub("Wie funktionieren Deepfakes?")
body("Eine KI wird mit sehr vielen Bildern oder Tonaufnahmen einer "
     "Person trainiert. Sie lernt deren Mimik, Stimme und Bewegungen "
     "so genau, dass sie daraus neue, künstliche Inhalte erzeugen "
     "kann. Je mehr Trainingsmaterial vorhanden ist, desto "
     "überzeugender wird die Fälschung.")
sub("Erscheinungsformen")
bullet("Ein Gesicht wird in einem Video durch ein anderes ersetzt.",
       "Face-Swap:&nbsp;&nbsp;")
bullet("Lippenbewegungen werden an einen neuen, erfundenen Text "
       "angepasst.", "Lip-Sync:&nbsp;&nbsp;")
bullet("Eine Stimme wird geklont und sagt frei erfundene Sätze.",
       "Voice-Cloning:&nbsp;&nbsp;")
bullet("Vollständig erfundene Gesichter von Menschen, die es nicht "
       "gibt.", "Synthetische Bilder:&nbsp;&nbsp;")
sub("Warum sind Deepfakes gefährlich?")
bullet("Rufschädigung und Mobbing durch gefälschte Aussagen oder "
       "Bilder.")
bullet("Betrug, z. B. ein gefälschter Anruf der „Chefin“, der zu "
       "einer Überweisung auffordert.")
bullet("Politische Manipulation durch erfundene Reden kurz vor Wahlen.")
bullet("Verlust von Vertrauen: Wenn alles gefälscht sein könnte, "
       "glaubt man auch echten Aufnahmen nicht mehr.")
sub("Woran erkennt man einen Deepfake?")
dtable(["Bereich", "Verräterische Anzeichen"],
       [["Augen / Mimik", "unnatürliches oder fehlendes Blinzeln, "
         "starrer Blick"],
        ["Übergänge", "flackernde Kanten an Haaren, Ohren, Hals oder "
         "Brille"],
        ["Licht & Schatten", "Schatten passen nicht zur Lichtquelle, "
         "Hauttöne wirken seltsam"],
        ["Lippen & Ton", "Lippenbewegung und Stimme sind nicht exakt "
         "synchron"],
        ["Audio", "metallischer Klang, gleichförmige Betonung, "
         "fehlende Atemgeräusche"],
        ["Kontext", "Gibt es die Aufnahme bei seriösen Medien? Wer "
         "hat sie zuerst gepostet?"]], [20, 50])
tip("Bei verdächtigen Videos hilft die einfache Frage: „Würde diese "
    "Person das wirklich so sagen – und berichtet eine "
    "vertrauenswürdige Quelle darüber?“ Im Zweifel nicht teilen und "
    "melden.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.6
head("4.3.6", "Informationen auf dem Prüfstand")
lead("Bevor man eine Information glaubt oder weitergibt, sollte man "
     "sie kurz prüfen. Dafür eignet sich die Methode der W-Fragen: Sie "
     "lässt sich auf jeden Beitrag, jedes Video und jede Schlagzeile "
     "anwenden.")
sub("Die W-Fragen zur Quellenprüfung")
dtable(["Frage", "Worauf man achtet"],
       [["Wer?", "Wer steckt hinter der Information? Gibt es einen "
         "Autor, ein Impressum, eine überprüfbare Person?"],
        ["Was?", "Welche Aussage wird gemacht? Gibt es Belege, Zahlen, "
         "Originalquellen – oder nur Behauptungen?"],
        ["Wann?", "Wie aktuell ist die Information? Wird ein altes "
         "Ereignis als neu dargestellt?"],
        ["Wo?", "Wo wurde es zuerst veröffentlicht? Originalquelle "
         "oder nur Weiterleitung?"],
        ["Warum?", "Welche Absicht steckt dahinter – informieren, "
         "überzeugen, verkaufen, manipulieren?"],
        ["Wie?", "Wie ist es formuliert – sachlich oder stark "
         "emotional, einseitig, reisserisch?"]], [16, 54])
sub("Angewendetes Beispiel")
body("Schlagzeile: „SKANDAL! Wissenschaftler verschweigen DAS – jetzt "
     "teilen, bevor es gelöscht wird!“")
bullet("Kein Autor, kein Impressum, anonyme Seite.", "Wer?&nbsp;&nbsp;")
bullet("Keine Studie, keine Zahlen, kein Beleg – nur eine "
       "Behauptung.", "Was?&nbsp;&nbsp;")
bullet("Kein Datum, nicht nachprüfbar.", "Wann?&nbsp;&nbsp;")
bullet("Aufforderung zum sofortigen Teilen, starke Emotionen, "
       "Großbuchstaben.", "Wie?&nbsp;&nbsp;")
body("Ergebnis: Mehrere klare Warnsignale – die Information ist nicht "
     "vertrauenswürdig und sollte nicht geteilt werden.")
info("Eine einzelne Auffälligkeit macht eine Quelle nicht automatisch "
     "falsch. Je mehr Warnsignale jedoch zusammenkommen, desto "
     "vorsichtiger sollte man sein.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.7
head("4.3.7", "Grundlegende Methoden des Faktenchecks")
lead("Faktencheck bedeutet, eine Behauptung systematisch zu "
     "überprüfen, statt sie einfach zu glauben. Dafür gibt es "
     "einfache, bewährte Methoden.")
sub("Die SIFT-Methode (vier Schritte)")
numbered(1, "Nicht sofort reagieren oder teilen. Erst innehalten.",
         "Stop – ")
numbered(2, "Wer steht hinter der Quelle? Ist sie bekannt und "
            "seriös?", "Investigate – ")
numbered(3, "Berichten andere, unabhängige und seriöse Quellen "
            "dasselbe?", "Find – ")
numbered(4, "Behauptung, Zitat oder Bild bis zum Ursprung "
            "zurückverfolgen.", "Trace – ")
sub("Seitwärts lesen (Lateral Reading)")
body("Statt nur die verdächtige Seite selbst zu lesen, öffnet man "
     "weitere Tabs und sucht in unabhängigen Quellen nach "
     "Informationen über den Anbieter und die Behauptung. So prüfen es "
     "auch professionelle Faktenchecker.")
sub("Bekannte Faktencheck-Portale")
dtable(["Portal", "Schwerpunkt"],
       [["CORRECTIV · Faktencheck", "Recherchen und Faktenchecks im "
         "deutschsprachigen Raum"],
        ["Mimikama", "Aufklärung über Internet-Falschmeldungen und "
         "Hoaxes"],
        ["dpa-Faktencheck", "Faktenchecks der Deutschen "
         "Presse-Agentur"],
        ["AFP Faktencheck", "internationale und deutschsprachige "
         "Überprüfungen"],
        ["tagesschau · Faktenfinder", "Einordnung aktueller "
         "Falschmeldungen"],
        ["EUvsDisinfo", "Sammlung pro-russischer Desinformation in "
         "der EU"]], [26, 44])
sub("Schritt-für-Schritt: eine Behauptung prüfen")
numbered(1, "Die Kernbehauptung in einem Satz zusammenfassen.")
numbered(2, "Schlüsselbegriffe in eine Suchmaschine eingeben.")
numbered(3, "Mehrere unabhängige, seriöse Quellen vergleichen.")
numbered(4, "Auf Faktencheck-Portalen nach dem Thema suchen.")
numbered(5, "Bei Bildern eine Bilderrückwärtssuche durchführen "
            "(siehe 4.3.8).")
numbered(6, "Erst dann entscheiden: glauben, verwerfen oder weiter "
            "prüfen.")
tip("Eine Information gilt als gut abgesichert, wenn mehrere "
    "voneinander unabhängige, seriöse Quellen dasselbe berichten.")
story.append(PageBreak())

# ---------------------------------------------------------------- 4.3.8
head("4.3.8", "Bildquellen überprüfen")
lead("Bilder wirken wie ein Beweis – genau deshalb werden sie oft für "
     "Desinformation missbraucht. Häufig ist das Foto echt, steht aber "
     "im falschen Zusammenhang.")
sub("Die Bilderrückwärtssuche")
body("Bei der Bilderrückwärtssuche sucht man nicht mit Wörtern, "
     "sondern mit dem Bild selbst. So findet man heraus, wo ein Bild "
     "zuerst und in welchem Zusammenhang es bereits aufgetaucht ist.")
dtable(["Werkzeug", "Nutzen"],
       [["Google Bilder / Google Lens", "weit verbreitet, findet "
         "ähnliche und ältere Treffer"],
        ["TinEye", "spezialisiert auf das Auffinden älterer Versionen "
         "eines Bildes"],
        ["Yandex Bildersuche", "oft stark bei Gesichtern und "
         "Bildausschnitten"],
        ["Bing Visual Search", "weitere unabhängige "
         "Vergleichsmöglichkeit"]], [28, 42])
sub("Kontext prüfen")
bullet("Wo und wann wurde das Bild zuerst veröffentlicht?")
bullet("Passen Wetter, Jahreszeit, Sprache auf Schildern, Architektur "
       "und Kleidung zum behaupteten Ort und Zeitpunkt?")
bullet("Wird dasselbe Bild von seriösen Medien anders beschrieben?")
sub("Hinweise auf Bildmanipulation")
bullet("Unstimmige Schatten und Spiegelungen.")
bullet("Unscharfe oder zu glatte Kanten an eingefügten Objekten.")
bullet("Sich wiederholende Muster (Hinweis auf Kopierstempel).")
bullet("Unterschiedliche Bildschärfe oder Auflösung in einzelnen "
       "Bereichen.")
sub("KI-generierte Bilder erkennen")
bullet("Fehlerhafte Hände und Finger, seltsame Zähne oder Ohren.")
bullet("Verzerrte oder sinnlose Schrift im Bild.")
bullet("Unlogische Hintergründe, asymmetrischer Schmuck oder Brillen.")
bullet("Übertrieben glatte, makellose Haut ohne natürliche Details.")
sub("Schritt-für-Schritt: ein Bild prüfen")
numbered(1, "Bild speichern oder Bildadresse kopieren.")
numbered(2, "In mindestens zwei Suchwerkzeugen rückwärts suchen.")
numbered(3, "Älteste Fundstelle und ursprünglichen Kontext bestimmen.")
numbered(4, "Mit der aktuellen Behauptung vergleichen – passt der "
            "Kontext?")
numbered(5, "Auf Anzeichen von Bearbeitung oder KI-Erzeugung achten.")
warn("Soziale Netzwerke entfernen oft die Metadaten (EXIF) von "
     "Bildern. Fehlende Metadaten sind daher kein Beweis für eine "
     "Fälschung – der Kontext bleibt entscheidend.")
story.append(PageBreak())

# ---------------------------------------------------------------- Fazit
head("", "Fazit und persönliche Reflexion")
body("Desinformation begegnet uns täglich – in sozialen Netzwerken, "
     "in Videos und in Nachrichten. Dieses Projekt hat gezeigt, dass "
     "man Falschinformationen nicht hilflos ausgeliefert ist: Wer "
     "Quellen prüft, Bilder rückwärts sucht und auf typische "
     "Warnsignale achtet, kann Fälschungen in vielen Fällen selbst "
     "entlarven.")
body("Besonders wichtig ist die einfachste Regel von allen: erst "
     "prüfen, dann teilen. Schon ein kurzer Moment des Innehaltens "
     "verhindert, dass man Desinformation unbewusst weiterverbreitet.")
sub("Persönliche Reflexion der Gruppe")
body("[Hier in 4–6 Sätzen ergänzen: Was war neu für euch? Welche "
     "Methode findet ihr am nützlichsten? Habt ihr selbst schon einmal "
     "eine Falschmeldung gesehen oder geteilt? Was werdet ihr in "
     "Zukunft anders machen?]")
story.append(PageBreak())

# ---------------------------------------------------------------- Quellen
head("", "Quellen und nützliche Werkzeuge")
sub("Faktencheck-Portale")
bullet("CORRECTIV – Faktencheck")
bullet("Mimikama – Verein zur Aufklärung über Internetmissbrauch")
bullet("dpa-Faktencheck – Deutsche Presse-Agentur")
bullet("AFP Faktencheck")
bullet("tagesschau – Faktenfinder")
sub("Werkzeuge zur Bildüberprüfung")
bullet("Google Bilder / Google Lens")
bullet("TinEye")
bullet("Yandex Bildersuche")
bullet("Bing Visual Search")
sub("Grundlage")
bullet("Unterrichtsmaterial digi-buch.lu – Themenbereich "
       "Desinformation (Aktivitäten 4.3.1 bis 4.3.8)")
story.append(Spacer(1, 18))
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
            return  # Titelseite ohne Kopf-/Fusszeile
        self.saveState()
        self.setFont('Helvetica', 8.5)
        self.setFillColor(GRAY)
        self.drawRightString(PW - MR, PH - 14 * mm,
                             "Projektmappe Desinformation — Pro Badge")
        self.setStrokeColor(LINE)
        self.setLineWidth(0.5)
        self.line(ML, PH - 16 * mm, PW - MR, PH - 16 * mm)
        self.drawCentredString(PW / 2.0, 12 * mm,
                               "Seite %d von %d" % (pno, total))
        self.restoreState()


def _np(canvas_, doc_):
    pass


frame = Frame(ML, MB, CW, PH - MT - MB, id='main',
              leftPadding=0, rightPadding=0, topPadding=0,
              bottomPadding=0)
doc = BaseDocTemplate(
    "Vorname1Nachname1_Vorname2Nachname2_Klasse.pdf",
    pagesize=A4, leftMargin=ML, rightMargin=MR,
    topMargin=MT, bottomMargin=MB,
    title="Projektmappe Desinformation — Pro Badge",
    author="Digital Sciences")
doc.addPageTemplates([PageTemplate(id='main', frames=[frame],
                                   onPage=_np)])


class TocDoc(BaseDocTemplate):
    pass


def after_flowable(flowable):
    if isinstance(flowable, Paragraph) and \
            flowable.style.name == 'ActHeading':
        doc.notify('TOCEntry', (0, flowable.getPlainText(), doc.page))


doc.afterFlowable = after_flowable
doc.multiBuild(story, canvasmaker=NumberedCanvas)
print("PDF erstellt: Vorname1Nachname1_Vorname2Nachname2_Klasse.pdf")
