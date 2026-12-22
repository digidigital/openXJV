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
**Severity:** medium to high – a single click on a document row is enough; no further
interaction or confirmation is needed.



**Credit.** Reported responsibly by external security researcher kta1kri https://github.com/kta1kri
