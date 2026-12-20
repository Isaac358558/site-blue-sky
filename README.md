# Site Blue Sky Agence

Site de Blue Sky, agence Média & Événementiel à Abidjan : https://blueskyagence.com

- **Modifier les textes, prix, équipe, photos, news, citations** : https://app.pagescms.org (connexion avec GitHub), dépôt `site-blue-sky`.
- Les contenus sont dans `data/*.json`, les photos envoyées dans `images/`.
- Netlify lance `python3 build.py`, qui fabrique le site dans `public/`. Chaque enregistrement dans Pages CMS met le site en ligne en 1 à 2 minutes.
- Mise en page : `modeles/style.css`, `modeles/site.js`, `build.py`. Images fixes et logos : `static/`.
