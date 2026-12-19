# plus.yaajes.com

The website of Yajes Plus (ياجس بلس): Arabic at `/`, English at `/en/`.
Static HTML and CSS, no build step. Every push to `main` deploys with GitHub Pages
(`.github/workflows/pages.yml`). Before each deploy, `.github/refresh.py` points the download
button, version and size at the latest Yajes Plus release; a scheduled run every 3 hours
redeploys when a new release appears.

Pages: `/` `/start/` `/download/` `/terms/` `/goodbye/` (same paths under `/en/`), `404.html`.
Contact: help@yaajes.com
