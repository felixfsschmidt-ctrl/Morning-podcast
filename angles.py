"""Editorial questions, separate from attributed feed quotations."""
import re

# Order matters. Prefer precise terms over the broader fallback angles.
ANGLES = [
(r'betrug|betrüg|fälsch|missbrauch', """
Wie kann ich als Kunde bei einem ungewöhnlichen Angebot erkennen, wer eigentlich dahintersteht?
Ich würde die Reise eines einzelnen Kaufs nachzeichnen. Nehmen wir eine Ladekarte aus einem Onlineangebot. Auf der Karte steht ein bekannter Name. Die Rechnung kommt von einer zweiten Firma. Und das Geld soll auf ein Konto einer dritten Firma gehen. Da würde ich vor dem Bezahlen erst einmal beim Anbieter nachfragen.
Und welche Frage sollte ein Produktteam nach so einer Meldung stellen?
Ob sich das Angebot überhaupt überprüfen lässt. Könnte ich zum Beispiel in der offiziellen App sehen, ob die Karte zu meinem Vertrag gehört, welcher Tarif hinterlegt ist und wer meine Fragen zur Abrechnung beantwortet? Das wäre ein guter Test für den nächsten Durchgang mit Kunden.
"""),
(r'parlament|gesetz|verordnung|quote|flottengrenz|regulier', """
Was würdest du nach dieser Nachricht in einer Produktplanung ändern?
Zuerst würde ich drei Dinge auf eine Zeitachse schreiben. Wann fällt die Entscheidung, ab wann gelten die Regeln und wann treffen sie das erste Fahrzeug, das wir gerade entwickeln? Zwischen diesen Terminen können Jahre liegen. Gerade bei einer politischen Meldung lohnt sich der Blick auf das Verb. Ein Vorschlag lässt andere Fragen offen als eine bereits geltende Regel.
Wie sähe das in einem konkreten Projekt aus?
Nehmen wir ein Auto, das kurz vor dem Marktstart steht. Für dieses Auto könnten die bisherigen Annahmen weiter passen. Beim Nachfolger würde ich zwei Varianten rechnen und den Zeitpunkt markieren, an dem das Team sich spätestens für eine davon entscheiden muss.
"""),
(r'server|rechenzentr|cloud compute|rechenleistung|chip', """
Was von der Rechenleistung spüre ich eigentlich, wenn ich im Auto eine Frage stelle?
Probieren wir es gedanklich aus. Du sitzt in einem Parkhaus und fragst nach einem freien Ladeplatz entlang deiner Route. Bis du eine Antwort hörst, muss das System deine Sprache verstehen, die Route abgleichen und aktuelle Belegungsdaten bekommen. Jeder dieser Schritte kostet Zeit. Eine schnellere Berechnung hilft wenig, wenn die Verbindung im Parkhaus abreißt.
Wie könnte ich die Wirkung im Alltag messen?
Ich würde dieselbe Frage einmal bei guter Verbindung und einmal unter schwierigen Bedingungen stellen. Dann stoppe ich die Zeit bis zur ersten brauchbaren Antwort. Und ich höre genau hin, ob der Assistent offen sagt, wenn ihm gerade aktuelle Daten fehlen.
"""),
(r'agent|computer use|eigenständig|assistent|automatisier', """
Welche Aufgabe würdest du einem solchen Assistenten als Erstes geben?
Eine, bei der man nachher leicht sieht, ob alles stimmt. Stell dir vor, du hast fünf Belege für Ladestrom auf einer Dienstreise gesammelt. Der Assistent soll eine Tabelle mit Datum, Ort und Betrag vorbereiten. Einen der Belege hast du versehentlich zweimal fotografiert. Genau diese kleine Falle macht den Versuch interessant.
Worauf achtest du außer auf die Summe?
Ich will von jeder Zeile zum passenden Beleg springen können. Und wenn sich zwei Einträge ähneln, möchte ich wissen, warum das System einen davon aussortiert hat. Zum Schluss ändere ich einen Betrag von Hand und prüfe, ob die Korrektur beim nächsten Durchlauf noch da ist.
"""),
(r'produktion|werk |fertigung|band |debrecen|auslieferung', """
Welche Zahl würdest du bei einer Meldung aus der Produktion danebenlegen?
Die Zeit zwischen Bestellung und Übergabe. Stell dir vor, du wartest seit Wochen auf ein Auto. Dann liest du, wie viele Fahrzeuge das Werk inzwischen gebaut hat. Für deinen Liefertermin ist entscheidend, ob die passende Variante dabei ist und ob sie schon auf dem Weg zum Händler ist.
Wie könnte man das in der App verständlich machen?
Ich würde an jedem Schritt zeigen, wann die Information zuletzt bestätigt wurde. Ein fest eingeplanter Produktionstermin, ein fertig gebautes Fahrzeug und eine bestätigte Abholung sind drei verschiedene Dinge. Wenn sich die Prognose verschiebt, hilft mir ein kurzer Hinweis dazu, welcher Schritt gerade mehr Zeit beansprucht als erwartet.
"""),
(r'lade|batterie|akku|reichweite|kilowatt', """
Wie würdest du das für eine lange Fahrt einordnen?
Ich würde zwei Routen für denselben Freitagabend planen. Die erste führt direkt über die Autobahn. Die zweite hat einen kurzen Umweg, dafür kann ich die Ladepause mit dem Abendessen verbinden. Entscheidend ist für mich die Zeit, die ich am Ende tatsächlich zusätzlich brauche. Dazu zählen auch die Abfahrt von der Autobahn und die Suche nach der richtigen Säule.
Welche Information sollte der Routenplaner dazu liefern?
Eine Alternative, bevor ich die letzte günstige Abfahrt verpasse. Und eine Schätzung, mit welcher Reserve ich dort ankommen würde. Dann kann ich bei einem belegten Standort rechtzeitig entscheiden, ob ich warte oder gleich die nächste Station ansteuere.
"""),
(r'\bki\b|openai|claude|modell|gemini|sprach', """
Wie ließe sich der praktische Nutzen für ein Entwicklungsteam testen?
Ich würde eine Handvoll abgeschlossener Fehlerberichte nehmen und die Lösung zunächst ausblenden. Eine Meldung beschreibt ein Problem auf Deutsch, eine zweite dasselbe Verhalten auf Englisch. Bei einer dritten sieht das Ergebnis ähnlich aus, die Ursache liegt aber ganz woanders. Jetzt soll die Software sortieren, welche Fälle zusammengehören.
Wo liegt dabei die eigentliche Schwierigkeit?
Ein sauber formulierter Absatz wirkt schnell überzeugend. Deshalb würde ich für jede Zuordnung die entscheidende Textstelle verlangen. Anschließend kann das Team die bekannten Lösungen wieder einblenden und vergleichen. Interessant sind besonders die Fälle, in denen eine falsche Zuordnung viel Zeit bei der Fehlersuche gekostet hätte.
"""),
(r'bmw|fahrzeug|auto|elektro|suv|motor', """
Welche Frage würdest du nach dieser Meldung bei einer Probefahrt stellen?
Ich würde gern wissen, wie sich das Auto in den ersten fünf Minuten am Morgen anfühlt. Stell dir einen kalten Tag vor. Du hast Handschuhe an, die Scheibe ist beschlagen und du willst auf dem Weg zur Arbeit noch jemanden abholen. Wie schnell bekommst du die Scheibe frei und das zusätzliche Ziel in die Navigation?
Warum gerade so eine alltägliche Situation?
Weil dabei mehrere Funktionen fast gleichzeitig gefragt sind. Im Stand kann ich mich in Ruhe durch jedes Menü bewegen. Im Alltag freue ich mich über eine gut erreichbare Taste und darüber, dass die Navigation meinen ursprünglichen Plan nach dem Zwischenstopp noch kennt.
"""),
(r'.', """
Was wäre für dich bei dieser Nachricht der nächste Schritt?
Ich würde eine konkrete Erwartung aufschreiben und in vier Wochen noch einmal nachsehen. Wenn ein Anbieter eine Neuerung ankündigt, interessiert mich vor allem, wer sie in Deutschland tatsächlich nutzen kann. Dazu brauche ich eine verfügbare Version, passende Geräte und Klarheit über die Kosten.
Was würde das für den Vergleich mit einem anderen Angebot ändern?
Ich würde beide Angebote an derselben Aufgabe messen. Dabei zählt auch die Zeit für die Einrichtung. Eine Funktion, die mir jeden Tag eine Minute spart, darf am Anfang etwas Arbeit machen. Bei einer Funktion, die ich zweimal im Jahr brauche, sähe meine Rechnung ganz anders aus.
"""),
(r'.', """
Was fehlt uns für eine Entscheidung aus Sicht eines Produktteams?
Eine Rückmeldung von Menschen, die das Angebot zum ersten Mal sehen. Ich würde ihnen eine Aufgabe geben und zunächst schweigen. Besonders aufschlussreich ist der Moment, an dem jemand zögert und sich fragt, ob der letzte Schritt schon funktioniert hat.
Was machst du mit dieser Beobachtung?
Ich würde dieselbe Stelle mit einer kurzen Rückmeldung ergänzen und den Versuch mit einer zweiten Gruppe wiederholen. Wer auf Anhieb versteht, was gerade passiert ist, braucht seltener Hilfe. Genau das kann man zählen und anschließend mit den bisherigen Ergebnissen vergleichen. So bekommt die Diskussion im Team einen konkreten Bezug zum Alltag.
"""),
]


def discussion(key, used, today):
    for index, (pattern, text) in enumerate(ANGLES):
        if index not in used and re.search(pattern, key):
            used.add(index)
            return text.strip().splitlines()
    raise ValueError('Keine passende Einordnung')
