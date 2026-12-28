# Security

The app is a single page that runs in your browser. Its Content-Security-Policy blocks connections to any site, and
your shelves are stored in the browser's local storage, unencrypted. Anyone who can use your browser profile can read them.

Backups and AI answers are treated as untrusted: only known fields are kept, and text is always shown as text. An
AI's answer can't change stars, reviews or the status of titles you already have, and nothing is saved until you
approve it.

Online, storage is shared by all pages under `leducjjr.github.io`. If you'd rather keep your shelf apart from
them, use the downloaded version.

To report a problem privately, use
[Report a vulnerability](https://github.com/leducjjr/anime_and_manga_tracker/security/advisories/new).
