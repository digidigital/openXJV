# openXJV
🇬🇧 Viewer for XJustiz files used for file / data transfers between courts, lawyers, agencies, etc. in  Germany's ERV-System

🇩🇪 openXJV ist ein **kostenloses Anzeigeprogramm für XJustiz-Dateien (XJustiz Viewer)**, die im Rahmen des elektronischen Rechtsverkehrs (ERV) bei der Übertragung von Dokumenten Verwendung finden.

Dies ist z. B. **für die Akteneinsicht in Akten der Bundesanstalt für Arbeit (BA)** relevant, da diese auf elektronischem Wege lediglich Einzeldateien mit einem begleitenden XJustiz-Datensatz übermittelt. Erst das Auslesen des Datensatzes erzeugt aus der übermittelten "Dateisammlung" wieder eine sinnvolle Aktendarstellung.

**Es eignet sich auch zur Anzeige beliebiger XJustiz-Datensätze der "Schriftgutübermittlung" über beA, eBO, beN, beBPo, etc.** 

## Sicherheitsupdate 0.9.9 – bitte aktualisieren
**Version 0.9.9 schließt eine schwerwiegende Sicherheitslücke. Alle Nutzer früherer Versionen sollten umgehend aktualisieren.**

Bis einschließlich Version 0.9.8 wurden HTML- und XML-Anhänge einer XJustiz-Nachricht in der Vorschau mit eingeschaltetem JavaScript und Zugriff auf lokale Dateien angezeigt. Ein präparierter Anhang entsprechender Dateitypen hätte somit nach einem einzigen Klick auf die Dokumentenzeile Dateien lesen können, auf die der angemeldete Benutzer Zugriff hat (z. B. andere Akten), und diese an einen fremden Server senden. Die Lücke wurde durch einen externen Security-Researcher gemeldet. Eine aktive Nutzung der Lücke ist nicht bekannt. Die Einschleusung entsprechender Schaddokumente in den elektronischen Rechtsverkehr ist aufgrund der überwiegenden Nutzung des nicht betroffenen PDF-Formats und eindeutig identifizierbaren Sender eher unwahrscheinlich. 

Was sich mit 0.9.9 ändert:
* Anhänge, die keine PDF-Dateien sind (HTML, XML, Text, Bilder), werden in einer eigenen, abgeschotteten Vorschau angezeigt: ohne JavaScript, ohne Zugriff auf andere lokale Dateien und ohne Netzwerkzugriffe.
* Links in solchen Anhängen werden erst nach Rückfrage im Standard-Browser geöffnet. In HTML-Anhängen eingebundene Bilder aus anderen Dateien oder aus dem Internet sowie XSLT-Stylesheets von XML-Anhängen werden nicht mehr geladen. Wer einen solchen Anhang vollständig sehen möchte, kann ihn weiterhin per Doppelklick mit dem Standardprogramm öffnen.
* Dateinamen aus der XJustiz-Nachricht können nicht mehr auf Dateien außerhalb des Nachrichtenordners verweisen.
* In den Grunddaten (Instanzen, Beteiligte, Termin-Details) werden Werte aus der Nachricht nur noch als Text angezeigt. Bisher konnte eine präparierte Nachricht dort Formatierungen und Bildverweise einschleusen; unter Linux und macOS ließ sich openXJV damit beim Öffnen der Nachricht zum Absturz bringen, unter Windows hätte ein Bildverweis eine Verbindung zu einem fremden Netzlaufwerk auslösen können.
* Der PDF-Viewer (pdfjs-viewer-pyside6 ab 1.5.0) zeigt nur noch PDF-Dateien an und hat keine Netzwerkzugriffe; in PDF-Dokumenten eingebettetes JavaScript wird nicht mehr ausgeführt.
* Die veraltete Anzeigeoption „Chromium“ für PDF-Dateien wurde entfernt. Wer sie eingestellt hatte, nutzt automatisch wieder PDF.js; die Option „nativ“ (Öffnen im Standardprogramm) bleibt erhalten.

Siehe auch: [SECURITY.md](SECURITY.md)

## Funktionen
**openXJV unterstützt den XJustiz-Standard in den Versionen 3.6.2, 3.5.1, 3.4.1, 3.3.1, 3.2.1 sowie 2.4.1**. Es werden die wichtigsten Datentypen und Strukturen unterstützt - eine vollständige und abolut fehlerfreie Anzeige kann jedoch nicht garantiert werden. 
**Fachverfahren werden nicht unterstützt.**

* Darstellung der XJustiz-Nachricht in einer Aktenoberfläche
* Sortierfunktionen (alphabetisch / chronologisch)
* Filterfunktion über Dokumentenbezeichnung
* Volltextsuche in durchsuchbaren Dokumenten
* Texterkennung (OCR) für nicht-durchsuchbare Dokumentenscans
* Experimentelle KI-Unterstützung zur Dokumentenanalyse 
* Erstellung annotierbarer und bearbeitbarer PDF-Akten
* Favoritenfunktion

Ist die Texerkennung Tesseract inkl. der Erkennung für "Deutsch" und das Programm jbig2dec installiert, wird die Texerkennung für eingescannte - bisher nicht durchsuchbare - Dokumente unterstützt. Dies ermöglicht eine Volltextsuche über die Dokumenteninhalte. Der Windows-Installer und dasd Linux AppDir bringen die beiden Abhängigkeiten bereits mit. 

Die Inhalte der Nachricht lassen sich - sofern die Dateiformate unterstützt werden - in ein einzelnes PDF-Dokument umwandeln. 

## Werde Sponsor!

Du nutzt das Programm im kommerziellen Kontext? **Sei fair und unterstütze das Projekt!**: [Erwerbe ein Maintenance-Token (gern auch mehrere)!](https://openxjv.de/maintenance_token.html) 👍

## Installation
Die Installation ist mit einem Installer für Windows, einem AppImage für Linux (jeweils unter https://github.com/digidigital/openXJV/releases) und plattformübergreifend (Windows, Linux, macOS) mittels pip möglich: https://pypi.org/project/openXJV/

## Dokumentation
Das Benutzerhandbuch finden Sie in der Anwendung unter "Hilfe", hier auf Github im Unterverzeichnis "docs" oder zum Download auf https://openxjv.de  

Allgemeine Schulungsvideos auf [YouTube](https://www.youtube.com/watch?v=5Il65FuwW80&list=PLYwh5aIA0EYiSpG-rIWkc3ArgvlAIiYFa)

## Individuelle Schulungen / Einweisung in den Aktenviewer
Individuelle Schulung und Einweisung in die Nutzung des Aktenviewers online oder vor Ort: [Schulungsanfrage stellen!](mailto:support@digidigital.de?Subject=Schulungsanfrage)

## Anbieterkennzeichnung
[Kontaktdaten / Impressum des Softwareanbieters](https://openxjv.de/impressum.html)

2026-04-19 Björn Seipel
