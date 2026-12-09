# FAE Taounate · الجامعة الحرة للتعليم – المكتب الإقليمي بتاونات

Static website (Arabic + French) for the provincial office of the Fédération Autonome de l'Enseignement (UGTM) in Taounate, hosted on GitHub Pages.

- `index.html` – the whole site (Arabic RTL by default, French toggle, 4 style options).
- `assets/` – logos and photos.
- Contact form posts to Formspree: set `FORMSPREE_ID` in `index.html`.
- Custom domain: add a `CNAME` file containing the domain, then point DNS to GitHub Pages.

Every commit to `main` goes live automatically within about a minute. Visitors don't get cut off; they see the new version on their next page load.

## Share previews
Every bulletin, activity and article is shared through a small page in `s/` that carries its own title, text and picture (WhatsApp/Facebook previews).
After adding a post, run `python3 tools/make-share-pages.py` and commit `s/`. When the domain is bought, change `SITE` in that script and in index.html, then run it again.
