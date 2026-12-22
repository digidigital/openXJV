"""
Abgeschottete Vorschau für Anhänge, die keine PDF-Dateien sind (seit 0.9.9).

Anhänge aus XJustiz-Nachrichten stammen von Dritten und sind daher nicht
vertrauenswürdig. Bis Version 0.9.8 wurden HTML-, XML-, Text- und Bilddateien in
derselben Web-Ansicht angezeigt wie PDF.js - mit eingeschaltetem JavaScript und
Zugriff auf lokale Dateien. Ein präparierter HTML- oder XML-Anhang konnte so
beliebige Dateien des Benutzers lesen und per WebSocket versenden.

Diese Ansicht verwendet deshalb ein eigenes, namenloses (off-the-record) Profil,
in dem alles abgeschaltet ist, was für die reine Anzeige nicht nötig ist:

- kein JavaScript, keine Plugins, kein eingebauter Chromium-PDF-Viewer
  (PDF-Dateien zeigt ausschließlich PDF.js an),
- kein Zugriff aus der angezeigten Seite auf andere lokale Dateien,
- keine Netzwerkzugriffe (http, https, ws, wss, ftp) - auch keine WebSockets,
- keine Navigation weg vom angezeigten Dokument; angeklickte Links werden
  nach Rückfrage im Standard-Browser geöffnet,
- keine Berechtigungen (Kamera, Mikrofon, Standort, ...), keine neuen Fenster.

Die Schalter in ``PreviewSecurityConfig`` erlauben es, einzelne Fähigkeiten
wieder einzuschalten. WARNUNG: Jeder dieser Schalter öffnet die Lücke ganz oder
teilweise wieder. Sie sind nur für Fehlersuche und vertrauenswürdige Inhalte
gedacht und in der Oberfläche bewusst nicht erreichbar.
"""

from __future__ import annotations

import os
import warnings
from dataclasses import dataclass
from typing import Callable, List, Optional

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineProfile,
    QWebEngineSettings,
    QWebEngineUrlRequestInterceptor,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QMessageBox


# Schemata ohne Netz- und Dateizugriff
_INTERNAL_SCHEMES = frozenset({"data", "blob", "about", "qrc"})
# Schemata mit Netzzugriff
_REMOTE_SCHEMES = frozenset({"http", "https", "ws", "wss", "ftp"})
# Links, die nach Rückfrage extern geöffnet werden dürfen
_EXTERNAL_LINK_SCHEMES = frozenset({"http", "https", "mailto"})


@dataclass
class PreviewSecurityConfig:
    """Sicherheitsschalter der Vorschau. Voreinstellung: alles aus.

    WARNUNG: Jeder Schalter, der auf True gesetzt wird, erweitert die
    Angriffsfläche für präparierte Anhänge. Nur für Fehlersuche oder
    vertrauenswürdige Inhalte verwenden.
    """

    # WARNUNG: JavaScript in angezeigten HTML-/XML-Dateien ausführen.
    # Zusammen mit local_file_access entsteht wieder die Lücke aus 0.9.8.
    javascript_enabled: bool = False

    # WARNUNG: Angezeigte Seiten dürfen weitere lokale Dateien laden
    # (Bilder, Stylesheets, XSLT, ...). Ermöglicht das Lesen beliebiger Dateien.
    local_file_access: bool = False

    # WARNUNG: Angezeigte Seiten dürfen Inhalte aus dem Netz nachladen.
    # Verrät dem Absender, dass und wann ein Anhang geöffnet wurde, und
    # öffnet einen Kanal zum Abfluss von Daten.
    remote_content: bool = False

    def weakened_options(self) -> List[str]:
        """Liefert eine Warnung je eingeschaltetem Schalter."""
        texts = []
        if self.javascript_enabled:
            texts.append("javascript_enabled=True: Anhänge können Skripte ausführen.")
        if self.local_file_access:
            texts.append("local_file_access=True: Anhänge können lokale Dateien lesen.")
        if self.remote_content:
            texts.append("remote_content=True: Anhänge können Verbindungen ins Netz aufbauen.")
        return texts


def _norm_path(path: str) -> str:
    """Normalisiert einen Pfad für Vergleiche (Groß-/Kleinschreibung, Symlinks)."""
    return os.path.normcase(os.path.realpath(path))


class PreviewRequestInterceptor(QWebEngineUrlRequestInterceptor):
    """Lässt nur die Anfragen durch, die für die Anzeige der Datei nötig sind."""

    def __init__(self, config: PreviewSecurityConfig, parent=None) -> None:
        super().__init__(parent)
        self._config = config
        self._document: Optional[str] = None

    def set_document(self, path: Optional[str]) -> None:
        """Legt fest, welche Datei angezeigt wird (einzige erlaubte lokale Datei)."""
        self._document = _norm_path(path) if path else None

    def interceptRequest(self, info) -> None:
        url = info.requestUrl()
        scheme = url.scheme().lower()
        if scheme in _INTERNAL_SCHEMES:
            return
        if scheme == "file":
            if self._config.local_file_access:
                return
            if self._document is not None and _norm_path(url.toLocalFile()) == self._document:
                return
            info.block(True)
            return
        if scheme in _REMOTE_SCHEMES and self._config.remote_content:
            return
        info.block(True)


class PreviewPage(QWebEnginePage):
    """Seite, die nur das angezeigte Dokument laden darf."""

    def __init__(self, profile: QWebEngineProfile, parent=None,
                 open_external: Optional[Callable[[QUrl], None]] = None) -> None:
        super().__init__(profile, parent)
        self._parent_widget = parent
        self._open_external = open_external
        self._document: Optional[str] = None
        self._deny_permissions()

    def set_document(self, path: Optional[str]) -> None:
        self._document = _norm_path(path) if path else None

    def _deny_permissions(self) -> None:
        """Lehnt alle Berechtigungsanfragen ab (Kamera, Mikrofon, Standort, ...)."""
        if hasattr(self, "permissionRequested"):  # Qt >= 6.8
            def _deny(permission):
                try:
                    permission.deny()
                except Exception:
                    pass
            self.permissionRequested.connect(_deny)
        elif hasattr(self, "featurePermissionRequested"):
            def _deny_feature(origin, feature):
                try:
                    self.setFeaturePermission(
                        origin, feature,
                        QWebEnginePage.PermissionPolicy.PermissionDeniedByUser)
                except Exception:
                    pass
            self.featurePermissionRequested.connect(_deny_feature)

    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:
        scheme = url.scheme().lower()
        if scheme == "about":
            return True
        if scheme == "file" and self._document is not None \
                and _norm_path(url.toLocalFile()) == self._document:
            return True
        # Angeklickte externe Links: nach Rückfrage im Standard-Browser öffnen
        if nav_type == QWebEnginePage.NavigationType.NavigationTypeLinkClicked \
                and scheme in _EXTERNAL_LINK_SCHEMES and self._open_external is not None:
            answer = QMessageBox.question(
                self._parent_widget,
                "Link öffnen",
                "Der Anhang enthält einen Link zu\n\n"
                f"{url.toString()}\n\n"
                "Soll der Link im Standard-Browser geöffnet werden?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer == QMessageBox.StandardButton.Yes:
                self._open_external(url)
        return False

    def createWindow(self, window_type):  # noqa: N802 - Qt-API
        """Neue Fenster/Tabs sind nicht erlaubt."""
        return None


class PreviewView(QWebEngineView):
    """Web-Ansicht für die Vorschau von Anhängen (HTML, XML, Text, Bilder)."""

    def __init__(self, parent=None, config: Optional[PreviewSecurityConfig] = None,
                 open_external: Optional[Callable[[QUrl], None]] = None) -> None:
        super().__init__(parent)
        self.config = config or PreviewSecurityConfig()
        for text in self.config.weakened_options():
            warnings.warn(f"PreviewSecurityConfig.{text}", UserWarning, stacklevel=2)

        # Namenloses Profil: nichts wird auf die Festplatte geschrieben
        self._profile = QWebEngineProfile(self)
        self._profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
        self._profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self._interceptor = PreviewRequestInterceptor(self.config, self._profile)
        self._profile.setUrlRequestInterceptor(self._interceptor)

        self._page = PreviewPage(self._profile, self, open_external=open_external)
        self.setPage(self._page)
        self._apply_settings()
        self.setAcceptDrops(False)

    def profile(self) -> QWebEngineProfile:
        """Profil der Vorschau (z. B. für downloadRequested)."""
        return self._profile

    def _apply_settings(self) -> None:
        A = QWebEngineSettings.WebAttribute
        settings = self._page.settings()

        def set_attr(name: str, value: bool) -> None:
            attr = getattr(A, name, None)
            if attr is not None:
                settings.setAttribute(attr, value)

        set_attr("JavascriptEnabled", self.config.javascript_enabled)
        set_attr("LocalContentCanAccessFileUrls", self.config.local_file_access)
        set_attr("LocalContentCanAccessRemoteUrls", self.config.remote_content)
        set_attr("AutoLoadImages", True)
        for name in (
            "PluginsEnabled",
            "PdfViewerEnabled",
            "JavascriptCanOpenWindows",
            "JavascriptCanAccessClipboard",
            "JavascriptCanPaste",
            "AllowWindowActivationFromJavaScript",
            "LocalStorageEnabled",
            "WebGLEnabled",
            "Accelerated2dCanvasEnabled",
            "ScreenCaptureEnabled",
            "AllowRunningInsecureContent",
            "AllowGeolocationOnInsecureOrigins",
            "HyperlinkAuditingEnabled",
            "DnsPrefetchEnabled",
            "NavigateOnDropEnabled",
            "ErrorPageEnabled",
            "FullScreenSupportEnabled",
            "AutoLoadIconsForPage",
        ):
            set_attr(name, False)
        set_attr("WebRTCPublicInterfacesOnly", True)
        set_attr("PlaybackRequiresUserGesture", True)

    def show_file(self, path: str) -> None:
        """Zeigt eine lokale Datei an (absoluter Pfad)."""
        self._interceptor.set_document(path)
        self._page.set_document(path)
        self.setUrl(QUrl.fromLocalFile(path))

    def clear(self) -> None:
        """Leert die Vorschau."""
        self._interceptor.set_document(None)
        self._page.set_document(None)
        self.setUrl(QUrl("about:blank"))
