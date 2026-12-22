"""
Sichere Darstellung von Werten aus XJustiz-Nachrichten als Rich Text (seit 0.9.9).

Die Felder "Instanzen", "Beteiligte" und "Termin-Details" sind QTextEdits, die
per setHtml() befüllt werden. Bis 0.9.8 wurden Werte aus der XML ungeprüft in
dieses HTML eingesetzt. Ein Absender konnte so beliebiges Markup einschleusen,
zum Beispiel <img src="file:///dev/zero"> (Absturz beim Öffnen der Nachricht)
oder unter Windows <img src="file://server/freigabe/x.png"> (SMB-Verbindung zu
einem fremden Server, die den NTLM-Hash des Benutzers preisgeben kann).

Zwei Ebenen schützen davor:

1. ``escape_for_html()`` escapt alle Zeichenketten einer Datenstruktur genau
   einmal, bevor daraus HTML gebaut wird.
2. ``SafeTextDocument`` lädt keinerlei Ressourcen (Bilder, Stylesheets) nach.
   Das greift auch dann, wenn irgendwo ein Wert unescaped bleibt.
"""

from __future__ import annotations

import html
from types import SimpleNamespace
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QTextDocument
from PySide6.QtWidgets import QTextEdit


def escape_for_html(value: Any) -> Any:
    """Liefert eine Kopie, in der jede Zeichenkette HTML-escaped ist.

    Dictionaries behalten ihre Schlüssel, Listen und Tupel werden zu Listen.
    Andere Werte (Zahlen, None, ...) bleiben unverändert.
    """
    if isinstance(value, str):
        return html.escape(value, quote=True)
    if isinstance(value, dict):
        return {key: escape_for_html(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [escape_for_html(item) for item in value]
    return value


# Attribute der Akte, aus denen HTML für die Anzeige gebaut wird
_DISPLAY_ATTRIBUTES = (
    "grunddaten",
    "beteiligtenverzeichnis",
    "rollenverzeichnis",
    "erweiterungen",
    "termine",
)


def escaped_display_data(akte: Any) -> SimpleNamespace:
    """Escapte Kopie der Akten-Daten, die in HTML-Ansichten erscheinen.

    Fehlt der Akte ein Attribut, fehlt es auch in der Kopie (der aufrufende
    Code fängt AttributeError bereits ab).
    """
    data = SimpleNamespace()
    for name in _DISPLAY_ATTRIBUTES:
        if hasattr(akte, name):
            setattr(data, name, escape_for_html(getattr(akte, name)))
    return data


def _placeholder_image() -> QImage:
    image = QImage(1, 1, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    return image


class SafeTextDocument(QTextDocument):
    """QTextDocument, das keine Ressourcen nachlädt.

    Qt liest für <img src="..."> und Stylesheets sonst selbständig Dateien
    vom Datenträger bzw. unter Windows von Netzwerkfreigaben.

    Es genügt nicht, hier "nichts" zurückzugeben: Qts Bild-Handler versucht
    dann, die Datei direkt über ihren Namen zu laden. Deshalb wird für jedes
    Bild ein gültiger, transparenter 1x1-Platzhalter und für Stylesheets ein
    leerer Text geliefert.
    """

    def loadResource(self, resource_type, name):  # noqa: N802 - Qt-API
        if resource_type == QTextDocument.ResourceType.ImageResource:
            return _placeholder_image()
        if resource_type == QTextDocument.ResourceType.StyleSheetResource:
            return ""
        return None


def harden_text_edit(edit: QTextEdit) -> None:
    """Gibt einem QTextEdit ein SafeTextDocument (vorhandener Inhalt wird verworfen)."""
    edit.setDocument(SafeTextDocument(edit))
