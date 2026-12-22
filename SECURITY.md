# Security Policy

## Supported Versions

Only the latest release receives security updates. Please always use the
newest version.

| Version  | Supported          |
| -------- | ------------------ |
| 0.9.9    | :white_check_mark: |
| <= 0.9.8 | :x: (affected by the vulnerability described below) |

## Reporting a Vulnerability

Please use "Report a vulnerability" on the GitHub Security tab of this
repository to report a vulnerability privately.

## Fixed Vulnerabilities

### 0.9.9 – Local file disclosure via HTML/XML attachments in the preview

**Affected:** openXJV up to and including 0.9.8 (all platforms and
distributions: PyPI, Windows installer, AppImage).
**Fixed in:** openXJV 0.9.9 together with pdfjs-viewer-pyside6 1.5.0.
**Severity:** high – a single click on a document row is enough; no further
interaction or confirmation is needed.

**Description.** Attachments of an XJustiz message that are not PDF files
(HTML, XML, text, images) were previewed as `file://` pages in the same
QWebEngineView that hosts PDF.js. That view had JavaScript and
`LocalContentCanAccessFileUrls` enabled. A crafted `.html` attachment, or a
`.xml` attachment containing XHTML, could therefore read any file the user
can read and send it to a remote server over a WebSocket (WebSocket
connections are not covered by `LocalContentCanAccessRemoteUrls`). The page
could also reach the Python bridge of the PDF viewer. Since XJustiz files are
received from third parties, the sender of a message could read files of the
recipient, e.g. other case files.

A second, related weakness: attachment file names were taken from the XML
without validation, so a name such as `../../secret` could point outside the
folder of the message.

A third one: the "Instanzen", "Beteiligte" and appointment detail fields are
`QTextEdit`s filled with HTML, and values from the XML were inserted without
escaping. Qt's rich-text engine loads `<img>` sources from the file system
by itself. A crafted message with `<img src="file:///dev/zero">` crashed
openXJV as soon as it was opened (Linux, macOS). On Windows, an image
reference such as `file://server/share/x.png` resolves to a UNC path, which
can open an SMB connection to a foreign server and disclose the user's NTLM
hash (not verified). The sender could also inject misleading markup.

**Fix.**
- Non-PDF attachments are shown in a separate, locked-down web view
  (`openxjv/ui/preview_view.py`) with its own off-the-record profile:
  JavaScript, plugins, local file access from the page and all network
  requests (http, https, ws, wss, ftp) are disabled; navigation away from the
  document is blocked; links open in the system browser after confirmation;
  all permission requests are denied.
- Attachment file names from the XML are reduced to their last path
  component; the preview additionally refuses files outside the message
  folder.
- All values from the XML are HTML-escaped before they are inserted into
  the rich-text fields (`openxjv/ui/safe_html.py`), and these fields use a
  `QTextDocument` that never loads resources: every image is replaced by a
  transparent placeholder, every stylesheet by an empty one, so Qt does not
  fall back to reading the file. Message boxes are forced to plain text.
- The deprecated "Chromium" PDF display option was removed (a stored
  setting falls back to PDF.js). It required plugins and JavaScript in a
  web view that also displayed attachments.
- pdfjs-viewer-pyside6 1.5.0 hardens the PDF viewer itself: the viewer only
  displays the bundled PDF.js page, the Python bridge only answers that page,
  a request interceptor blocks all network requests (including WebSockets)
  and limits `file://` access to PDF.js and the loaded PDF, embedded PDF
  JavaScript is disabled, and unneeded browser features are switched off.

**Credit.** Reported responsibly by an external security researcher.
