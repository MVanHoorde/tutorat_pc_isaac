# Pointage vidéo (TP11, analyse d'un plongeon)

**Depuis le 29/11/2026**, premier jet : `outils/pointage/index.html`, carte « Pointage vidéo » dans la rubrique Outils.
Page autonome, sans compte ni serveur : la vidéo de l'élève reste dans la tablette, rien n'est enregistré ni envoyé.
Demande de M. Van Hoorde : un outil pour filmer un système, réaliser le pointage (origine des temps, origine
spatiale, échelle), exporter les données, et les travailler dans l'application avec un Python « en mode ECE », en
plusieurs niveaux choisis par un petit test.

**Aligné sur la fiche** `TP11 - Analyse d’un plongeon.docx` (29/11/2026, Téléchargements de M. Van Hoorde) : mêmes
étapes (1 Filmer · 2 Étalonner · 3 Pointer · 4 Exporter · 5 Choisir son niveau · 6 Partie A · 7 Partie B · 8 Partie C)
et mêmes numéros de questions (A : 3 à 5 ; B : 6 à 8 ; C : 10 à 12 ; D : 13 ; la question 9 se fait à la main, ou
en sous-figures au niveau « au-delà »). Toute modification de l'un se reporte sur l'autre.

## TP12, vidéo de secours à l'heure, réduction (29/11/2026)

- **TP12 · Chute parabolique** : `?tp=12` (onglets en haut de page). Vidéo de secours `tp12-chute-parabolique.mp4`
  (`TP9chuteparabolique.avi` converti : 640 × 500, 25 i/s, 24 images, étalon de 1 m surligné). Mention « (C) Eurosmart » :
  vidéo d'exemple de Latis Pro, publiée dans le dépôt sur décision de M. Van Hoorde (29/11/2026). Programmes à trois
  niveaux avec x et y : trajectoire, vx et vy, ay ou pente de vy(t), vecteurs vitesse et accélération, énergies ;
  au-delà : fonction derivee, quatre sous-figures, modèle polynomial (v0, angle, g), écart relatif de Em.
  Fiche `TP12 - Chute parabolique.docx` (Téléchargements) alignée : étapes 1 à 9, questions 1 à 12. Intitulé du
  chapitre (« Chapitre 2 – Mouvement dans un champ uniforme ») **à vérifier**.
- **Vidéo de secours à l'heure** (migration 009, `ressources_tp`) : grisée tant que l'heure réglée par l'enseignant
  pour la classe n'est pas passée ; élève non connecté à Résonance : grisée ; enseignant connecté : toujours ouverte.
  Tableau de bord → « Vidéos de secours des TP ». La migration programme le TP11 le 2/12/2026 et le TP12 le
  9/12/2026 à 8 h 45 (classe B1_T_3). Verrou pédagogique : le fichier reste public.
- **Sas de secours** (demande du 29/11/2026) : tant que la vidéo est grisée, *Fichiers* propose *Code du professeur…* ;
  le code tapé sur la tablette l'ouvre aussitôt, même avant l'heure, sans connexion ni base (utile si Supabase,
  le wifi ou la migration font défaut). Le code a été donné à M. Van Hoorde dans la conversation ; seule son
  empreinte SHA-256 est dans la page (`EMPREINTE_CODE_PROF`). Pour le changer :
  `python -c "import hashlib;print(hashlib.sha256('nouveau code'.encode()).hexdigest())"` (en minuscules), puis
  remplacer l'empreinte. Le Tableau de bord garde aussi *Ouvrir maintenant*, pour toute la classe d'un coup.
- **Réduction automatique** : au-delà du 720p, la vidéo est convertie à l'ouverture en une suite d'images JPEG
  (720p au plus), une par image de la vidéo, prises au milieu de chaque image ; barre de progression, *Annuler*.
  Banc (vidéo 1080p, carré qui avance de 12 px par image) : chaque image tombe à 0,2 px de sa position attendue
  (une image de décalage ferait 8 px).

## Fenêtre calquée sur Latis Pro (29/11/2026, demande de M. Van Hoorde)

Le logiciel de l'ECE est *Latis Pro* : la fenêtre reprend sa fenêtre *Séquence vidéo* (*Édition* > *Analyse de
séquences vidéos*), d'après l'aide de Latis Pro installée sur le PC du professeur (`Aide LatisPro_FRA.chm`, page
« Analyse de séquences vidéos », et ses captures). Repris : titre « Séquence vidéo - FICHIER - 30 images/s » ;
barre *Fichiers*, *Lecture*, *Stop*, *<<*, *<*, *>*, *>>*, « Image n/N » (numérotée à partir de 0) et
« Etalon : … m » ; panneau *Paramètres* : *Sélection de l'origine*, *Sélection de l'étalon* (longueur en m),
*Sens des axes* (4 choix), *Déplacement* absolu / relatif (« Réf. » saisie à chaque image), *Sélection manuelle des
points* → *Terminer la sélection manuelle* (origine et étalon grisés pendant le pointage), *ZOOM* + / − et sa loupe à
cercles pointillés, *Nouvelle étude*. Repères : origine en droites pointillées rouges, étalon en double flèche bleue,
points en croix vertes, réticule pointillé pendant la sélection. Courbes *Mouvement X*, *Mouvement Y* en fonction du
*Temps*, **t = 0 sur la première image pointée** (plus de bouton « t = 0 »). *Exportation…* ouvre une boîte
« Export de courbes » comme celle de Latis Pro (courbes disponibles / à exporter, TXT ou CSV, séparateurs).

Écarts gardés exprès : cibles de 44 px (tablette) ; curseur sous la vidéo ; *Fichiers* propose aussi la vidéo de
secours ; « Annuler le dernier point » ; **pas de pointage** (avancer de 1 à 5 images) et compteur de points, pour
garder 15 à 25 points à recopier à la main (demande du 29/11/2026). Non repris : *Sélection Auto des points*,
*Transférer vers les vecteurs*. **À vérifier dans Latis Pro** : l'origine des temps (première image pointée ?) et
les en-têtes exacts du CSV exporté (« Temps », « Mouvement X »…).

## Ce que fait la page

1. **La vidéo et le pointage.** « Filmer ou ouvrir une vidéo » (sur iPad, le sélecteur propose la caméra) ou
   « Vidéo du TP (secours) » : `tp11-plongeon.mp4`, la vidéo de M. Van Hoorde (`tp11_video.avi`, 640 × 480, 30 images/s,
   261 images) convertie en H.264 (1,4 Mo, aucune image perdue). Cadence détectée à l'ouverture
   (`requestVideoFrameCallback`), modifiable. Navigation image par image, zoom ×1 à ×4. Étalonnage, pointage : voir ci-dessus. Pointage : une loupe ×3, le point est posé au relâcher, puis l'image avance de
   1 à 5 images ; « Annuler », « Tout effacer ». Tout se recalcule si l'on replace l'étalon ou l'origine.
2. **Les mesures.** Tableau image / t / x / y (virgule décimale, case « point décimal ») ; un écart inhabituel entre
   deux images pointées est signalé ⚠. Exports : `data.csv` (t ; x ; y, point-virgule, point décimal, pour Python),
   CSV pour le tableur (virgule décimale, BOM pour Excel), copie pour le tableur (tabulations), image des pointés (PNG).
3. **Le Python du TP.** Test de 8 questions tirées des niveaux 1 à 3 du parcours (indices, `len`, `np.array`,
   `plt.plot`, boucle et `append`, nombre de vitesses, tranches, énergie vectorisée). Conseil : 7-8 → au-delà,
   5-6 → confirmé, sinon ECE ; l'élève peut choisir un autre niveau. Le moteur du parcours (`../python/parcours.js`,
   Pyodide dans un worker) n'est chargé qu'à l'ouverture d'un niveau : le pointage seul ne télécharge rien.

| Niveau | Outils Python | Parties |
|---|---|---|
| ECE (attendu à l'épreuve) | listes, `for`, `append`, `……` à remplacer par une formule | A y(t) · B vy, ay, \|a\|max en g · C Ec, Epp, Em · D vecteurs vitesse (pour aller plus loin) |
| Confirmé (dans le programme, parcours niveaux 2-3) | `np.array`, `np.arange`, tranches, méthode centrée, `np.max(np.abs())`, `plt.quiver` | A · B · C · D vecteurs vitesse et accélération |
| Au-delà du programme (étiqueté, « rien n'est exigé au bac ») | `def`, sous-figures, `np.polyfit` degré 2, puissance d'une force | A dérivée + trois courbes côte à côte (Q.7) · B chute libre dans l'air ? · C force de l'eau en poids |

Les vérifications portent sur **les mesures de l'élève** (recalculées dans le check à partir de ses `dt` et `y`) :
aucune valeur attendue n'est figée. Méthode simple ou centrée acceptées. Messages constants (le compteur « k / n »
compte des messages distincts).

## Choix faits sans vous (29/11/2026) — à valider

- [ ] **Les listes à remplir** : l'élève tape `dt` (sa réponse à la Q.3) et la liste `y` ; les dates sont calculées
      (`t.append(i * dt)`, ou `np.arange(len(y)) * dt`). Moitié moins de saisie que t et y, et `dt` relie la Q.3 au code.
      Le collage reste interdit comme dans le parcours, sauf depuis son propre code : d'une partie à l'autre, l'élève
      copie-colle ses lignes `dt` et `y`.
- [ ] **Une partie du TP = un éditeur** (A, B, C, D) plutôt qu'un seul fichier modifié au fil du TP : le moteur ne
      vérifie qu'un script qui s'exécute sans erreur ; un fichier unique avec des `……` en partie B bloquerait la partie A.
- [ ] **Méthode la plus simple (Q.5)** au niveau ECE : (y[i+1] − y[i]) / dt, vitesse datée de t[i]. Méthode centrée
      au niveau confirmé (comme le niveau 3 du parcours).
- [ ] **Solutions** (code seul, sans interprétation) ouvertes après un premier essai, comme dans le parcours. À retirer ?
- [ ] **Vidéo de secours : pas d'étalon visible.** La règle n'est pas dans le champ ; il faut donner aux élèves une
      longueur connue (hauteur de l'éprouvette, écart entre deux graduations lisibles…). Laquelle ?
- [ ] **Masse du Playmobil** (partie C) : à peser, ou valeur donnée sur la fiche ?
- [ ] Seuils du test (7 et 5 sur 8) et contenu des 8 questions.
- [ ] Texte de la page en vouvoiement (comme le parcours) ; la carte des Outils tutoie, comme les autres cartes.

## Règles

- Rien n'est collecté : ni compte, ni `localStorage`, ni envoi. Un avertissement retient la page si des points existent.
- Aucune requête externe : polices et Pyodide auto-hébergés (charte et moteur du parcours Python).
- Le moteur du parcours n'est pas modifié : la page reprend sa grammaire (`.exo`, `.py`, `py-check`, `.aide`,
  `details.solution`). Une correction du moteur profite aux deux.
- Pas de `.seance` sur cette page : le moteur numéroterait les étapes des trois niveaux à la suite.
- Vidéo de secours **téléchargée entière** puis ouverte depuis la mémoire : sans requêtes partielles (Range), un
  navigateur ne sait pas se déplacer dans une vidéo en cours de chargement (vu au banc, 29/11/2026).

## Essais (`essai/`)

- `generer_video_essai.py` : vidéo **simulée** (figurine de 15 g lâchée 25 cm au-dessus d'un aquarium, règle de
  20 cm, 60 images/s) et `valeurs-simulees.txt` (la vérité du modèle). Jamais proposée aux élèves ;
  `index.html?video=essai` la charge à la place de la vidéo du TP.
- `banc.py` (Playwright Python, Chrome de bureau pour le H.264), depuis `Tutorat/` : pointe la vidéo simulée aux
  positions vraies, compare le tableau, passe le test, exécute la partie A du niveau ECE, mesure à 390 px.
  Le 29/11/2026 : 31 points, écart maximal 0,5 mm ; test 8/8 → au-delà ; partie A 2/2 ; aucune erreur JavaScript ;
  pas de défilement horizontal à 390 px. Captures dans `essai/captures/` (ignorées par Git).
  Le banc injecte aussi une solution dans les 9 autres éditeurs (B, C, D des niveaux ECE et confirmé ; A, B, C
  au-delà) : toutes les vérifications passent (|a|max 2,5 g ; a_air = −9,79 m·s⁻² ; force de l'eau 2,7 fois le poids).
- Vidéo du TP : 261 images à 30 images/s ; image 159 affichée au bon instant (5,28 s) ; cadence détectée 30.
- Non testé : iPad réel (caméra, vidéos HEVC de l'iPad, loupe au doigt).

`©2026 Loïc Van Hoorde – CC BY-NC 4.0` dans le pied de page, avec la mention de transparence des TP.
