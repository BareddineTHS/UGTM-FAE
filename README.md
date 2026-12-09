# FAE Taounate · الجامعة الحرة للتعليم – المكتب الإقليمي بتاونات

Static website (Arabic + French) for the provincial office of the Fédération Autonome de l'Enseignement (UGTM) in Taounate, hosted on GitHub Pages at https://ugtm-fae.github.io/UGTM-FAE/ (repo owned by the union's GitHub organization `ugtm-fae`).

- `index.html` – the whole site (Arabic RTL by default, French toggle, 4 style options).
- `assets/` – logos and photos.
- Contact form posts to Formspree: set `FORMSPREE_ID` in `index.html`.
- Custom domain: add a `CNAME` file containing the domain, then point DNS to GitHub Pages.

Every commit to `main` goes live automatically within about a minute. Visitors don't get cut off; they see the new version on their next page load.

## Share previews
Every bulletin, activity and article is shared through a small page in `s/` that carries its own title, text and picture (WhatsApp/Facebook previews).
After adding a post, run `python3 tools/make-share-pages.py` and commit `s/`. 

## Changing the site address (one switch)
The address lives in one place: `SITE` at the top of `tools/make-share-pages.py`. When the domain is bought, change that line, add a `CNAME` file with the domain, run the script and commit. It rewrites every copy of the address in `index.html` (canonical, previews, QR code), the share pages and the share texts.
