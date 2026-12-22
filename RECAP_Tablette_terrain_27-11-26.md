# Récapitulatif — Appli iPad « Tablette terrain » A2GEO (au 27/11/2026, mis à jour le 22/12/2026)

À coller au début d'une nouvelle conversation.

## 1. Où en est-on

| Élément | État |
|---|---|
| Appli en ligne | `https://topoa2geo-sys.github.io/4_TABLETTE_Ipad_A2geo/ipad_bo_terrain.html` (dépôt GitHub **public** `topoa2geo-sys/4_TABLETTE_Ipad_A2geo`, branche `master`). Créateur de dossiers : `https://topoa2geo-sys.github.io/4_TABLETTE_Ipad_A2geo/createur_dossiers.html` |
| Version en ligne | **« v3.0 · rév. 19 »** (22/12/2026) : bouton « Dossier iPad » (raccourci `A2GEO Dossier`) |
| Fichier de travail | `ipad_bo_terrain.html` (celui qui est en ligne, identique à `ipad_bo_terrain_v19.html` ; les v11 à v18 sont les étapes précédentes) |
| Notice | v4 du 11/11/2026, publiée sous `notice_tablette_terrain_A2GEO.pdf` à côté de l'appli (bouton « ? »). **Antérieure aux rév. 17 et 18 : à vérifier** |
| Générateur du tableau de bornage | `2_SUITE_a2geo_API_moduleo\prototype_tableau_bornage_interactif.py` + modèle `maquette_tableau_bornage_terrain.html` (modifiés le 19/11, voir §4) |

**Pour repartir : partir de `ipad_bo_terrain.html`** (rév. 19), pas d'une ancienne version.

## 2. Ce que fait l'appli (description rédigée à la v16)

- **En-tête :** bouton « ? » (notice PDF), « v3.0 · rév. N » et date de mise à jour.
- **Barre DÉBUT / FIN :** plage horaire de l'intervention, enregistrée dans `_DATE_REFERENCE.txt` (Drive `3-SCANS_terrain`) et dans une copie sur l'iPad. Elle est retrouvée au « Charger ».
- **Onglet 1 « 🏕️ Préparer terrain » :**
  - liste en lecture seule des documents de `2-prepa_BO`, avec une alerte si le Tableau BO ou la Prépa BO manque ;
  - **un seul bouton vert « 📥 Télécharger les documents »** : feuille de partage iOS, « Enregistrer dans Fichiers », dossier `A2GEO/AAAA_NNN`. Un ZIP n'est proposé qu'en secours. Plus d'Adobe.
- **Onglet 2 « 📤 2-Retour terrain (PDF & photos) », dans l'ordre :**
  1. bloc « 📐 Tableau de bornage interactif » : choisir le `_interactif.html`, puis le bouton vert « Ouvrir », qui l'ouvre dans un nouvel onglet Safari (page blob, le JavaScript s'exécute) ;
  2. bloc « 📐 Tableau de bornage signé » : choisir le `Tableau-BO_AAAA_NNN_sign.html` (Téléchargements). Le nom est contrôlé (affaire chargée, `_sign`, `.html` ; les suffixes iOS « 2 » et « (1) » sont tolérés). Envoi vers `3-SCANS_terrain` avec Écraser / Ignorer ;
  3. Photos : Raccourci iOS « A2GEO Photos terrain » filtré DÉBUT/FIN, puis envoi vers `4-photos` ;
  4. PDF : renommage automatique `_sign`, puis envoi vers `3-SCANS_terrain`.
- **Sécurité (v14) :** aucun envoi (photos, PDF, tableau) tant qu'aucune affaire n'est réellement chargée. Le « Charger » efface l'affaire précédente dès qu'il démarre.

## 3. Réorganisation des 2 onglets (étape 2) — ouverture depuis le Drive faite en rév. 17

La description ci-dessous est la demande d'origine. Le code indique que l'ouverture directe du tableau depuis le Drive existe depuis la rév. 17 ; le reste de la liste n'a pas été recontrôlé.

**Le problème d'origine :** il est illogique d'aller dans « Retour terrain » pour ouvrir le tableau qu'on remplit *pendant* le bornage.

**Cible :**
- **Onglet 1 « Préparer terrain »** :
  - sur la ligne du tableau `Tableau-BO_AAAA_NNN_interactif.html` de la liste `2-prepa_BO`, ajouter un bouton **« 📐 Ouvrir »** qui récupère le fichier **directement depuis le Drive** (l'appli a déjà le jeton : `GET files/{id}?alt=media`), en fait une page blob `text/html` et l'ouvre dans un nouvel onglet Safari. Plus de fichier à chercher dans Téléchargements ;
  - garder aussi un « Choisir un fichier » de secours, pour un `_saisie.html` enregistré sur l'iPad (voir §4) ou un usage sans Drive.
- **Onglet 2 « Retour terrain »** : ne garder **que l'envoi** du tableau signé (bloc actuel), puis photos et PDF. Retirer le bloc « Ouvrir ».
- **Point à vérifier :** le partage multi-fichiers du bouton vert inclut le `.html` du tableau, mais `html` est absent de `MIME_PAR_EXT` (il part en `application/octet-stream`). Si iOS refuse, l'appli bascule sur le ZIP. Ajouter `html: "text/html"` si besoin, à tester sur l'iPad.
- **Ensuite :** mettre à jour la notice (sections 8 et 10.1) si elle ne décrit pas ce fonctionnement.

## 4. Fait le 19/11 — étape 1 : « le fichier est la source de vérité »

**Le constat :** « 💾 Sauvegarder maintenant » n'écrivait que dans la mémoire du navigateur (localStorage, propre à un appareil). Le fichier `.html` ne changeait jamais. C'était risqué : historique effacé, autre appareil ou autre navigateur, et tout était perdu.

**Modifications dans `2_SUITE_a2geo_API_moduleo` (rien n'est commité) :**
- le modèle HTML n'existait que dans le dossier temporaire d'une ancienne session. Il est copié dans le projet : `maquette_tableau_bornage_terrain.html` ;
- `prototype_tableau_bornage_interactif.py` lit ce modèle (`MAQUETTE_SOURCE = DIR\maquette_…html`), avec un message clair s'il est absent.

**Nouveautés du tableau :**
- **📄 Enregistrer le fichier** : télécharge `Tableau-BO_AAAA_NNN_interactif_saisie.html`, avec la saisie intégrée en JSON (`<script id="etat-embarque">`). Ce JSON est relu en priorité à l'ouverture, sans internet, sur n'importe quel appareil ;
- **💾 Sauvegarde rapide** (navigateur) : simple filet. Elle n'est proposée à l'ouverture que si elle est plus récente que le fichier ;
- **⬆ Importer (JSON)** et **⬇ Exporter (JSON)** au format `{format:"a2geo-tableau-bornage", version:1, affaire, enregistreLe, verrouille, etat[]}`. L'ancien export (simple tableau) reste importable ;
- **🔒 Verrouiller** : le `_sign.html` embarque aussi le JSON (signatures en image). C'est la base du futur import Cogeo ;
- **défaut corrigé :** un `_sign.html` rouvert dupliquait les lignes (4 au lieu de 2). Il porte maintenant le marqueur `data-verrouille="1"` ;
- **alerte « pensez à Enregistrer le fichier »** et avertissement de Chrome à la fermeture si des modifications ne sont pas dans un fichier.

**Tests :** 33 contrôles par simulation (jsdom), tous OK. **Pas encore testé dans un vrai Chrome ni sur l'iPad.**

**Fichier de test :** `nouveau_modele_tableau\Tableau-BO_2026_231_interactif.html`, **sur le PC seulement** : il contient des données personnelles et n'est jamais envoyé sur GitHub.

## 5. Limites et points ouverts

- **Distribution aux autres postes :** la mise à jour automatique de la Suite (`publier_mise_a_jour.py`, `mj.DONNEES_AUTORISEES`) ne livre que des `.py`. Le modèle `.html` n'arrive donc pas sur l'autre poste, et le générateur n'y fonctionne pas. La modification est délicate, car un poste refuse un paquet contenant un type de fichier inconnu : il faut publier une version de transition.
- Les tableaux générés **avant le 19/11** (ancien modèle) n'ont pas les nouveaux boutons : il faut les régénérer.
- **Étape 3 :** import Cogeo depuis le JSON, et éventuellement un mode hors ligne de l'appli (à tester sur iOS).
- Le partage multi-fichiers (onglet 1) n'a pas été confirmé explicitement avec un `.html` dans le lot.

## 6. Rappels pratiques

- **Déployer :** modifier `ipad_bo_terrain.html` dans le dossier `4_TABLETTE_Ipad_A2geo` du PC, puis commiter : l'envoi sur GitHub est automatique et la page est en ligne une à deux minutes après. Ne plus modifier le fichier directement sur GitHub ni dans `a2geo-outils`. Ouvrir ensuite avec `?v=<nombre jamais utilisé>` et vérifier « rév. N ».
- **Dépôt public :** aucune donnée personnelle ni tableau généré ne doit être commité.
- Éviter « Effacer historique et données de sites » sur l'iPad sans avoir d'abord envoyé les saisies sur le Drive.
- **Toujours incrémenter « rév. N »** et n'envoyer qu'un seul fichier final par version.
- Sur l'iPad, un `.html` touché dans Fichiers (Quick Look) n'exécute pas le JavaScript : le tableau paraît vide. Sur le Drive, on ne voit que le code. Il faut toujours passer par Safari, via l'appli.
- Sur le PC, un double-clic dans l'explorateur fonctionne (Chrome).
- Une page Safari fermée ne se rouvre pas sans réseau : ouvrir l'appli et le tableau avant de partir, et laisser l'onglet ouvert.
