# Étapes Python de l'outil de pointage vidéo (TP11 plongeon, TP12 chute parabolique).
# Lancer depuis ce dossier :  python etapes.py   → réécrit la zone « ÉTAPES PYTHON » de ../index.html.
#
# Une étape est décrite UNE fois ; les trois niveaux en découlent (décision de M. Van Hoorde, 29/11/2026) :
#   · ECE       : le programme est donné, l'élève complète les « …… » (formules, mesures) ;
#   · confirmé  : le même programme, mais les tracés sont vides aussi (plt.plot, axes, titre) ;
#   · au-delà   : seulement les commentaires des parties ; l'élève écrit tout.
# Les étapes s'enchaînent, toutes ouvertes (07/12/2026) : une étape pas encore commencée part du code de la
# précédente, et du code validé dès que la précédente est validée. Aucune solution n'est affichée ; les indices
# ne donnent jamais de code : l'élève vient chercher le professeur.
import pathlib, re
from html import escape

ICI = pathlib.Path(__file__).resolve().parent
PAGE = ICI.parent / 'index.html'
DEBUT, FIN = '<!-- ÉTAPES PYTHON : début (généré par sources/etapes.py) -->', '<!-- ÉTAPES PYTHON : fin -->'

# ------------------------------------------------------------------ vérifications communes
COMMUN = r'''
_g = globals()
def _liste(_n):
    try:
        return [float(_v) for _v in _g.get(_n)]
    except Exception:
        return None
def _proche(_a, _b):
    return _a is not None and _b is not None and len(_a) == len(_b) and len(_b) > 0 and all(abs(_p - _q) <= 1e-6 + 1e-6 * abs(_q) for _p, _q in zip(_a, _b))
def _d1(_f, _dt):
    return [(_f[_i + 1] - _f[_i]) / _dt for _i in range(len(_f) - 1)]
def _dc(_f, _dt):
    return [(_f[_i + 1] - _f[_i - 1]) / (2 * _dt) for _i in range(1, len(_f) - 1)]
def _derivee_ok(_v, _f, _dt):
    return _f is not None and (_proche(_v, _d1(_f, _dt)) or _proche(_v, _dc(_f, _dt)))
def _courbes(_n):
    try:
        return any(len(_k.get_xdata()) == _n for _a in _figure.axes for _k in _a.get_lines())
    except Exception:
        return False
def _fleches():
    try:
        return sum(1 for _a in _figure.axes for _c in _a.collections if type(_c).__name__ == 'Quiver')
    except Exception:
        return 0
def _nombres():
    import re as _re
    return [float(_s) for _s in _re.findall(r'-?\d+(?:\.\d+)?', _sortie)]
_dt = _g.get('dt')
_dt_ok = isinstance(_dt, (int, float)) and 0 < _dt <= 0.5
'''

# ------------------------------------------------------------------ TP11
TP11 = [
 dict(id='a', etape=6, titre='La position (Q3 à Q5)', attendus=2,
  contexte="Les dates se calculent à partir de la durée <code>dt</code> entre deux positions pointées : 0, dt, 2 dt…",
  questions=["Compléter <code>dt</code> (votre réponse à Q3) et la liste <code>y</code> : les valeurs de <i>Mouvement Y</i>, recopiées à la main, dans l'ordre, point décimal.",
             "Exécuter. Votre hypothèse de Q1 est-elle confirmée ? Regardez l'écart entre deux positions successives, avant et après l'entrée dans l'eau."],
  aide=["La durée entre deux positions est celle entre deux images, multipliée par le nombre d'images sautées à chaque clic.",
        "Une liste s'écrit entre crochets, les valeurs séparées par des virgules, avec un point décimal."],
  ece='''import matplotlib.pyplot as plt

# Mesures du pointage, recopiées à la main depuis le tableau (point décimal)
dt = ……        # durée entre deux positions successives, en s (Q3)
y = [……]       # positions verticales (Mouvement Y), en m

# Dates : 0, dt, 2 dt…
t = []
for i in range(len(y)):
    t.append(i * dt)

# Graphique y = f(t)
plt.plot(t, y, 'b+')
plt.xlabel('t (s)')
plt.ylabel('y (m)')
plt.title('Position verticale au cours du temps')
plt.grid()
plt.show()''',
  audela='''# Bibliothèques

# Mesures : dt, durée entre deux positions (en s), et la liste y des positions verticales (en m)

# Dates : la liste t, une date par position

# Graphique y = f(t) : points non reliés, axes légendés, titre
''',
  check='''
_y = _liste('y')
if not _dt_ok:
    indice("dt : la durée entre deux positions pointées, en secondes, avec un point décimal.")
elif _y is None or len(_y) < 5:
    indice("La liste y doit contenir toutes vos positions (au moins 5).")
else:
    ok("Mesures — dt et la liste y sont remplis.")
    if _courbes(len(_y)):
        ok("Q4 — La courbe y = f(t) est tracée : comparez-la à votre hypothèse.")
    else:
        indice("Le graphique doit montrer toutes les positions y en fonction des dates t.")
'''),
 dict(id='b', etape=7, titre="La vitesse et l'accélération (Q6 à Q8)", attendus=3,
  contexte="Méthode la plus simple : la vitesse entre deux positions successives est la variation de position divisée par la durée qui les sépare. Même idée pour l'accélération, à partir des vitesses.",
  questions=["Compléter le calcul de <code>vy</code> (Q6), exécuter et observer la courbe (Q7).",
             "Compléter le calcul de <code>ay</code>, puis la conversion de |a| maximale en g (Q8)."],
  aide=["Vitesse : variation de position entre deux images, divisée par la durée qui les sépare.",
        "Accélération : la même idée, appliquée à la vitesse.",
        "Une accélération en g : combien de fois g = 9,81 m/s² ?"],
  ece='''
# ---------- Étape 7 : vitesse et accélération ----------
g = 9.81       # intensité de la pesanteur, en m/s²

# Vitesse verticale, entre deux positions successives (Q6)
vy = []
for i in range(len(y) - 1):
    vy.append(……)
tv = t[:-1]    # une date de moins que de positions

plt.plot(tv, vy, 'r+')
plt.xlabel('t (s)')
plt.ylabel('vy (m/s)')
plt.title('Vitesse verticale')
plt.grid()
plt.show()

# Accélération verticale : même méthode, appliquée à la vitesse
ay = []
for i in range(len(vy) - 1):
    ay.append(……)
ta = tv[:-1]

plt.plot(ta, ay, 'g+')
plt.xlabel('t (s)')
plt.ylabel('ay (m/s²)')
plt.title('Accélération verticale')
plt.grid()
plt.show()

# Plus grande valeur absolue de l'accélération (Q8)
amax = 0
for a in ay:
    if abs(a) > amax:
        amax = abs(a)
print('|a| maximale :', round(amax, 1), 'm/s², soit', round(……, 1), 'g')''',
  audela='''
# ---------- Étape 7 : vitesse et accélération ----------
# Vitesse verticale vy (méthode de votre choix) et ses dates tv

# Graphique vy = f(t)

# Accélération verticale ay et ses dates ta

# Graphique ay = f(t)

# amax : plus grande valeur absolue de ay ; l'afficher en m/s² et en g
''',
  check='''
_y, _vy, _ay = _liste('y'), _liste('vy'), _liste('ay')
if not _dt_ok or not _y:
    indice("Les mesures dt et y de l'étape précédente ont disparu : revenez au code de départ.")
elif not _derivee_ok(_vy, _y, _dt):
    indice("Q6 : vy n'est pas encore juste. Variation de position divisée par la durée, dans le bon ordre : la position suivante moins la position actuelle.")
else:
    ok("Q6 — vy est calculée.")
    if not _derivee_ok(_ay, _vy, _dt):
        indice("Q8 : ay n'est pas encore juste. Même méthode que pour la vitesse, appliquée à vy.")
    else:
        ok("Q8 — ay est calculée.")
        _am = max(abs(_a) for _a in _ay) / 9.81
        if any(abs(_v - _am) <= 0.06 + 0.01 * _am for _v in _nombres()):
            ok("Q8 — |a| maximale est affichée en g.")
        else:
            indice("Q8 : affichez aussi |a| maximale en g, c'est-à-dire comparée à g = 9,81 m/s².")
'''),
 dict(id='c', etape=8, titre='Les énergies (Q12 à Q14)', attendus=2, rappel=True,
  contexte="",
  questions=["Indiquer la masse <code>m</code> de la figurine, en kg (pesée, étape 8.1 de la fiche).",
             "Compléter les énergies cinétique et potentielle de pesanteur, exécuter. L'énergie mécanique est-elle conservée avant l'entrée dans l'eau ? Après (Q13) ?"],
  aide=["La masse s'écrit en kilogrammes.",
        "Le rappel de cours donne les deux formules ; le carré s'écrit ** en Python.",
        "L'énergie potentielle se calcule avec la position à la même date que la vitesse."],
  ece='''
# ---------- Étape 8 : énergies ----------
m = ……         # masse de la figurine, en kg

Ec = []
Epp = []
Em = []
for i in range(len(vy)):
    Ec.append(……)              # énergie cinétique, avec m et vy[i]
    Epp.append(……)             # énergie potentielle de pesanteur, avec m, g et y[i]
    Em.append(Ec[i] + Epp[i])  # énergie mécanique

plt.plot(tv, Ec, 'b+-', label='Ec')
plt.plot(tv, Epp, 'g+-', label='Epp')
plt.plot(tv, Em, 'r+-', label='Em')
plt.xlabel('t (s)')
plt.ylabel('énergie (J)')
plt.title('Énergies au cours de la chute')
plt.legend()
plt.grid()
plt.show()''',
  audela='''
# ---------- Étape 8 : énergies ----------
# Masse m de la figurine, en kg

# Énergies cinétique Ec, potentielle de pesanteur Epp et mécanique Em, aux dates tv

# Graphique des trois énergies en fonction du temps, avec une légende
''',
  check='''
_y, _vy, _Ec, _Epp, _Em = _liste('y'), _liste('vy'), _liste('Ec'), _liste('Epp'), _liste('Em')
_m = _g.get('m')
if not isinstance(_m, (int, float)) or _m <= 0:
    indice("m : la masse de la figurine, un nombre positif.")
elif _m > 5:
    indice("m doit être en kilogrammes.")
elif not _y or not _vy:
    indice("Les mesures et la vitesse des étapes précédentes ont disparu : revenez au code de départ.")
else:
    _n = len(_vy); _d = 1 if len(_y) - _n == 2 else 0
    _okc = _proche(_Ec, [0.5 * _m * _v ** 2 for _v in _vy])
    _okp = _proche(_Epp, [_m * 9.81 * _y[_i + _d] for _i in range(_n)])
    if _okc and _okp:
        ok("Q12 — Ec et Epp sont calculées.")
        if _Em is not None and _proche(_Em, [_a + _b for _a, _b in zip(_Ec, _Epp)]) and _courbes(_n):
            ok("Q12 — Em est calculée et tracée : décrivez son évolution.")
        else:
            indice("Il reste Em, et le graphique des trois énergies.")
    elif not _okc:
        indice("Ec n'est pas encore juste : revoyez la formule de l'énergie cinétique dans le rappel de cours.")
    elif _Epp is not None and _proche([-_v for _v in _Epp], [_m * 9.81 * _y[_i + _d] for _i in range(_n)]):
        indice("Epp a le mauvais signe : l'axe vertical est-il bien orienté vers le haut au pointage ?")
    else:
        indice("Epp n'est pas encore juste : revoyez la formule de l'énergie potentielle de pesanteur.")
'''),
 dict(id='d', etape=None, titre='Pour aller plus loin : les vecteurs vitesse (Q15)', attendus=1,
  contexte="La chute est verticale : sur une même verticale, les flèches se chevaucheraient. On place donc chaque position à sa date (<i>y</i> en fonction de <i>t</i>) et on dessine en chaque point le vecteur vitesse, vertical, de coordonnées (0 ; <i>v</i><sub>y</sub>).",
  info="<code>plt.quiver(X, Y, U, V, …)</code> dessine, au point (<i>X</i> ; <i>Y</i>), une flèche de coordonnées (<i>U</i> ; <i>V</i>). Avec <code>angles='xy', scale_units='xy', scale=30</code>, une vitesse de 3 m/s est représentée par une flèche de 0,1 m sur l'axe vertical.",
  questions=["Compléter les flèches, exécuter. Comment évoluent les vecteurs vitesse avant et après l'entrée dans l'eau ?"],
  aide=["La coordonnée verticale de chaque flèche est la vitesse verticale."],
  ece='''
# ---------- Pour aller plus loin : vecteurs vitesse ----------
# chaque position est placée à sa date, pour que les flèches (verticales) ne se chevauchent pas
plt.figure(figsize=(7, 5))
plt.plot(t, y, 'k+')
plt.quiver(t[:-1], y[:-1], [0] * len(vy), ……, color='blue', angles='xy', scale_units='xy', scale=30, width=0.005)
plt.xlabel('t (s)')
plt.ylabel('y (m)')
plt.title('Vecteurs vitesse au cours de la chute')
plt.show()''',
  audela='''
# ---------- Pour aller plus loin : vecteurs vitesse ----------
# Positions y en fonction du temps, et en chaque point le vecteur vitesse vertical (plt.quiver)
''',
  check='''
if _fleches() >= 1:
    ok("Q15 — les vecteurs vitesse sont dessinés : décrivez leur longueur au fil de la chute.")
else:
    indice("Les flèches se dessinent avec plt.quiver.")
'''),
]

# ------------------------------------------------------------------ TP12
TP12 = [
 dict(id='a', etape=6, titre='La trajectoire (Q3 à Q5)', attendus=2,
  contexte="Les dates se calculent à partir de la durée <code>dt</code> entre deux positions pointées : 0, dt, 2 dt…",
  questions=["Compléter <code>dt</code> (votre réponse à Q3), puis les listes <code>x</code> et <code>y</code> : les valeurs de <i>Mouvement X</i> et de <i>Mouvement Y</i>, recopiées à la main, dans l'ordre, point décimal.",
             "Exécuter. Décrire la trajectoire (Q5)."],
  aide=["La durée entre deux positions est celle entre deux images, multipliée par le nombre d'images sautées à chaque clic.",
        "Les deux listes ont autant de valeurs : une par image pointée."],
  ece='''import matplotlib.pyplot as plt

# Mesures du pointage, recopiées à la main depuis le tableau (point décimal)
dt = ……        # durée entre deux positions successives, en s (Q3)
x = [……]       # positions horizontales (Mouvement X), en m
y = [……]       # positions verticales (Mouvement Y), en m

# Dates : 0, dt, 2 dt…
t = []
for i in range(len(x)):
    t.append(i * dt)

# Trajectoire y = f(x)
plt.plot(x, y, 'b+')
plt.xlabel('x (m)')
plt.ylabel('y (m)')
plt.title('Trajectoire de la balle')
plt.axis('equal')
plt.grid()
plt.show()''',
  audela='''# Bibliothèques

# Mesures : dt (en s), et les listes x et y des positions (en m)

# Dates : la liste t, une date par position

# Trajectoire y = f(x) : points non reliés, axes légendés, titre, même échelle sur les deux axes
''',
  check='''
_x, _y = _liste('x'), _liste('y')
if not _dt_ok:
    indice("dt : la durée entre deux positions pointées, en secondes, avec un point décimal.")
elif _x is None or _y is None or len(_x) < 5:
    indice("Les listes x et y doivent contenir toutes vos positions (au moins 5).")
elif len(_x) != len(_y):
    indice("x et y n'ont pas le même nombre de valeurs : une par image pointée.")
else:
    ok("Mesures — dt, x et y sont remplis.")
    if _courbes(len(_x)):
        ok("Q4 — La trajectoire y = f(x) est tracée : décrivez-la.")
    else:
        indice("Le graphique doit montrer toutes les positions : y en fonction de x.")
'''),
 dict(id='b', etape=7, titre="La vitesse et l'accélération (Q6 à Q8)", attendus=3,
  contexte="Méthode la plus simple : entre deux positions successives, chaque coordonnée de la vitesse est la variation de la coordonnée de position divisée par la durée qui les sépare.",
  questions=["Compléter <code>vx</code> et <code>vy</code> (Q6), exécuter : comment évolue chaque coordonnée (Q7) ?",
             "Compléter <code>ax</code> et <code>ay</code> : leurs valeurs moyennes sont affichées. Les comparer à 0 et à <i>g</i> (Q8)."],
  aide=["Chaque coordonnée de la vitesse : variation de la coordonnée de position entre deux images, divisée par la durée.",
        "L'accélération : la même idée, appliquée aux coordonnées de la vitesse."],
  ece='''
# ---------- Étape 7 : vitesse et accélération ----------
g = 9.81       # en m/s²

# Coordonnées de la vitesse, entre deux positions successives (Q6)
vx = []
vy = []
for i in range(len(x) - 1):
    vx.append(……)
    vy.append(……)
tv = t[:-1]    # une date de moins que de positions

plt.plot(tv, vx, 'b+', label='vx')
plt.plot(tv, vy, 'r+', label='vy')
plt.xlabel('t (s)')
plt.ylabel('vitesse (m/s)')
plt.title('Coordonnées de la vitesse')
plt.legend()
plt.grid()
plt.show()

# Coordonnées de l'accélération : même méthode, appliquée à la vitesse (Q8)
ax = []
ay = []
for i in range(len(vx) - 1):
    ax.append(……)
    ay.append(……)
print('ax moyenne :', round(sum(ax) / len(ax), 2), 'm/s²')
print('ay moyenne :', round(sum(ay) / len(ay), 2), 'm/s²')''',
  audela='''
# ---------- Étape 7 : vitesse et accélération ----------
# Coordonnées vx et vy de la vitesse, et leurs dates tv

# Graphique de vx et vy en fonction du temps, avec une légende

# Coordonnées ax et ay de l'accélération ; afficher leurs valeurs moyennes
''',
  check='''
_x, _y, _vx, _vy, _ax, _ay = _liste('x'), _liste('y'), _liste('vx'), _liste('vy'), _liste('ax'), _liste('ay')
if not _dt_ok or not _x or not _y:
    indice("Les mesures de l'étape précédente ont disparu : revenez au code de départ.")
elif not (_derivee_ok(_vx, _x, _dt) and _derivee_ok(_vy, _y, _dt)):
    indice("Q6 : vx ou vy n'est pas encore juste. Variation de la coordonnée divisée par la durée, la position suivante moins la position actuelle.")
else:
    ok("Q6 — vx et vy sont calculées.")
    if _courbes(len(_vx)):
        ok("Q7 — vx et vy sont tracées : comment évolue chacune ?")
    if _derivee_ok(_ax, _vx, _dt) and _derivee_ok(_ay, _vy, _dt):
        ok("Q8 — ax et ay sont calculées : comparez-les à 0 et à g.")
        if sum(_ay) / len(_ay) > 0:
            indice("ay moyenne est positive, alors que la balle retombe : l'axe vertical est-il bien orienté vers le haut au pointage ?")
    else:
        indice("Q8 : ax ou ay n'est pas encore juste. Même méthode que pour la vitesse, appliquée à vx et vy.")
'''),
 dict(id='c', etape=8, titre='Les vecteurs vitesse et accélération (Q9)', attendus=1,
  contexte="",
  info="<code>plt.quiver(X, Y, U, V, …)</code> dessine, au point (<i>X</i> ; <i>Y</i>), une flèche de coordonnées (<i>U</i> ; <i>V</i>). Avec <code>angles='xy', scale_units='xy', scale=20</code>, 20 m/s font une flèche de 1 m ; avec <code>scale=50</code>, 50 m/s² font une flèche de 1 m.",
  questions=["Compléter les coordonnées des flèches : vitesses en bleu, accélérations en rouge. Exécuter.",
             "Décrire la direction, le sens et la longueur des vecteurs. Est-ce cohérent avec la deuxième loi de Newton (Q9) ?"],
  aide=["Les flèches bleues ont pour coordonnées celles de la vitesse, les rouges celles de l'accélération."],
  ece='''
# ---------- Étape 8 : vecteurs vitesse et accélération ----------
plt.figure(figsize=(7, 5))
plt.plot(x, y, 'k+')
plt.quiver(x[:-1], y[:-1], ……, ……, color='blue', angles='xy', scale_units='xy', scale=20, width=0.004)
plt.quiver(x[:-2], y[:-2], ……, ……, color='red', angles='xy', scale_units='xy', scale=50, width=0.004)
plt.axis('equal')
plt.xlabel('x (m)')
plt.ylabel('y (m)')
plt.title('Vecteurs vitesse (bleu) et accélération (rouge)')
plt.show()''',
  audela='''
# ---------- Étape 8 : vecteurs vitesse et accélération ----------
# Trajectoire, vecteurs vitesse (bleu) et vecteurs accélération (rouge), même échelle sur les deux axes
''',
  check='''
_n = _fleches()
if _n >= 2:
    ok("Q9 — vitesses et accélérations sont dessinées : décrivez-les.")
elif _n == 1:
    indice("Il manque un des deux jeux de flèches.")
else:
    indice("Les flèches se dessinent avec plt.quiver.")
'''),
 dict(id='d', etape=9, titre='Les énergies (Q12 à Q14)', attendus=2, rappel=True,
  contexte="",
  questions=["Indiquer la masse <code>m</code> de la balle, en kg (pesée, étape 9.1 de la fiche).",
             "Compléter les énergies, exécuter. L'énergie mécanique est-elle conservée (Q13) ?"],
  aide=["La masse s'écrit en kilogrammes.",
        "Le carré de la vitesse est la somme des carrés de ses deux coordonnées."],
  ece='''
# ---------- Étape 9 : énergies ----------
m = ……         # masse de la balle, en kg

Ec = []
Epp = []
Em = []
for i in range(len(vx)):
    Ec.append(……)              # avec m, vx[i] et vy[i]
    Epp.append(……)             # avec m, g et y[i]
    Em.append(Ec[i] + Epp[i])

plt.plot(tv, Ec, 'b+-', label='Ec')
plt.plot(tv, Epp, 'g+-', label='Epp')
plt.plot(tv, Em, 'r+-', label='Em')
plt.xlabel('t (s)')
plt.ylabel('énergie (J)')
plt.title('Énergies au cours du mouvement')
plt.legend()
plt.grid()
plt.show()''',
  audela='''
# ---------- Étape 9 : énergies ----------
# Masse m de la balle, en kg

# Énergies cinétique Ec, potentielle de pesanteur Epp et mécanique Em, aux dates tv

# Graphique des trois énergies en fonction du temps, avec une légende
''',
  check='''
_y, _vx, _vy, _Ec, _Epp, _Em = _liste('y'), _liste('vx'), _liste('vy'), _liste('Ec'), _liste('Epp'), _liste('Em')
_m = _g.get('m')
if not isinstance(_m, (int, float)) or _m <= 0:
    indice("m : la masse de la balle, un nombre positif.")
elif _m > 5:
    indice("m doit être en kilogrammes.")
elif not _y or not _vx or not _vy:
    indice("Les mesures et la vitesse des étapes précédentes ont disparu : revenez au code de départ.")
else:
    _n = len(_vx); _d = 1 if len(_y) - _n == 2 else 0
    _okc = _proche(_Ec, [0.5 * _m * (_vx[_i] ** 2 + _vy[_i] ** 2) for _i in range(_n)])
    _okp = _proche(_Epp, [_m * 9.81 * _y[_i + _d] for _i in range(_n)])
    if _okc and _okp:
        ok("Q12 — Ec et Epp sont calculées.")
        if _Em is not None and _proche(_Em, [_a + _b for _a, _b in zip(_Ec, _Epp)]) and _courbes(_n):
            ok("Q12 — Em est calculée et tracée : décrivez son évolution.")
        else:
            indice("Il reste Em, et le graphique des trois énergies.")
    elif not _okc:
        indice("Ec n'est pas encore juste : v² est la somme des carrés des deux coordonnées de la vitesse.")
    else:
        indice("Epp n'est pas encore juste : revoyez la formule de l'énergie potentielle de pesanteur.")
'''),
 # Remédiation du 07/12/2026 (M. Van Hoorde) : les flèches rouges de l'étape 8 sont souvent penchées, voire vers le
 # haut. Ce n'est pas une erreur de code : dériver deux fois divise chaque erreur de pointé par dt² (0,0016 s²).
 dict(id='e', etape=None, titre="Pour aller plus loin : une seule flèche, l'accélération moyenne", attendus=2,
  contexte="Le pointage n'est jamais parfait. Pour obtenir l'accélération, on dérive deux fois les positions : chaque petite erreur de pointé est divisée par <code>dt</code> × <code>dt</code> = 0,04 × 0,04 = 0,0016 s². C'est pourquoi les flèches rouges de l'étape 8 partent un peu dans tous les sens. En faisant la moyenne, ces erreurs se compensent en grande partie.",
  questions=["Compléter <code>ax_moy</code> et <code>ay_moy</code>, exécuter.",
             "Comparer cette flèche unique aux flèches rouges de l'étape 8 : direction, sens, valeur. Laquelle est la plus proche du vecteur champ de pesanteur ? Pourquoi ?"],
  aide=["Une moyenne : la somme des valeurs divisée par leur nombre. L'étape 7 l'affiche déjà.",
        "La flèche est placée au milieu de la trajectoire ; seule sa direction, son sens et sa longueur comptent."],
  ece='''
# ---------- Pour aller plus loin : l'accélération moyenne ----------
ax_moy = ……    # moyenne des valeurs de la liste ax, en m/s²
ay_moy = ……    # moyenne des valeurs de la liste ay, en m/s²
print('accélération moyenne : ax =', round(ax_moy, 2), 'm/s² ; ay =', round(ay_moy, 2), 'm/s²')

milieu = len(x) // 2
plt.figure(figsize=(7, 5))
plt.plot(x, y, 'k+')
plt.quiver(x[milieu], y[milieu], ax_moy, ay_moy, color='red', angles='xy', scale_units='xy', scale=50, width=0.006)
plt.axis('equal')
plt.xlabel('x (m)')
plt.ylabel('y (m)')
plt.title('Accélération moyenne : une seule flèche')
plt.show()''',
  audela='''
# ---------- Pour aller plus loin : l'accélération moyenne ----------
# Moyennes ax_moy et ay_moy des coordonnées de l'accélération, affichées

# Trajectoire et une seule flèche rouge, l'accélération moyenne, au milieu de la trajectoire
''',
  check='''
_ax, _ay = _liste('ax'), _liste('ay')
_am, _bm = _g.get('ax_moy'), _g.get('ay_moy')
def _moy_ok(_v, _l):
    try:
        _m = sum(_l) / len(_l)
        return abs(float(_v) - _m) <= 1e-6 + 1e-6 * abs(_m)
    except Exception:
        return False
if not _ax or not _ay:
    indice("Les accélérations de l'étape 7 ont disparu : revenez au code de départ.")
elif not (_moy_ok(_am, _ax) and _moy_ok(_bm, _ay)):
    indice("ax_moy ou ay_moy n'est pas encore juste : la somme des valeurs divisée par leur nombre.")
else:
    ok("Les moyennes sont calculées : comparez ay_moy à g.")
    if _fleches() >= 1:
        ok("La flèche moyenne est dessinée : comparez-la aux flèches rouges de l'étape 8.")
    else:
        indice("La flèche se dessine avec plt.quiver.")
'''),
]

RAPPEL = {
 11: '''<details class="rappel"><summary>Rappel de cours — Énergies</summary>
          <p>Pour un objet de masse <i>m</i> (en kg), de vitesse <i>v</i> (en m·s⁻¹), à l'altitude <i>y</i> (en m, axe vers le haut) dans le champ de pesanteur <i>g</i> = 9,81 N·kg⁻¹ :</p>
          <p class="formule tex">E_c = \\frac{1}{2}\\, m\\, v^2 \\qquad E_{pp} = m\\, g\\, y \\qquad E_m = E_c + E_{pp}</p>
          <p>Les énergies s'expriment en joules (J). <i>E</i><sub>pp</sub> = 0 à l'origine choisie (la surface de l'eau, par exemple).</p>
        </details>''',
 12: '''<details class="rappel"><summary>Rappel de cours — Énergies</summary>
          <p>Pour un objet de masse <i>m</i> (en kg), de vitesse <i>v</i> (en m·s⁻¹), à l'altitude <i>y</i> (en m, axe vers le haut) dans le champ de pesanteur <i>g</i> = 9,81 N·kg⁻¹ :</p>
          <p class="formule tex">E_c = \\frac{1}{2}\\, m\\, v^2 \\quad\\text{avec}\\quad v^2 = v_x^2 + v_y^2 \\qquad E_{pp} = m\\, g\\, y \\qquad E_m = E_c + E_{pp}</p>
          <p>Les énergies s'expriment en joules (J).</p>
        </details>''',
}

PLOT = re.compile(r"^(\s*)plt\.(plot|xlabel|ylabel|title|quiver)\(.*\)\s*(#.*)?$", re.M)
def confirme(code):
    """Niveau confirmé : le code ECE, avec les tracés vides (plt.plot, axes, titre, flèches)."""
    return PLOT.sub(lambda m: f"{m.group(1)}plt.{m.group(2)}(……)", code)

NIVEAUX = [('ece', 'Niveau ECE', 'Le programme est donné : vous complétez les « …… » (mesures, formules). C\'est le niveau attendu le jour de l\'épreuve.'),
           ('confirme', 'Niveau confirmé', 'Le même programme, mais les tracés sont à écrire aussi : <code>plt.plot</code>, les légendes des axes et le titre.'),
           ('audela', 'Au-delà du programme', 'Seuls les commentaires des parties sont donnés : vous écrivez tout le programme, avec la méthode de votre choix. Ce n\'est pas exigé au bac.')]

def etape_html(tp, e, niv):
    eid = f'tp{tp}-{niv}-{e["id"]}'
    code = e['ece'] if niv == 'ece' else confirme(e['ece']) if niv == 'confirme' else e['audela']
    code = code.lstrip('\n') if e['id'] == 'a' else code.rstrip('\n')
    h = f'      <article class="exo etape-py" id="{eid}" data-etape="{e["id"]}"{" hidden" if e["id"] != "a" else ""}>\n'
    num = e['id'].upper()
    titre = (f'Étape {e["etape"]} – ' if e['etape'] else '') + e['titre']
    h += f'        <h3><span class="num">{num}</span> {escape(titre, quote=False)}</h3>\n'
    if e['id'] != 'a':
        h += '        <p class="note reprise">Le programme reprend votre code de l\'étape précédente ; la nouvelle partie est à la suite.</p>\n'
    if e.get('rappel'):
        h += '        ' + RAPPEL[tp] + '\n'
    if e.get('contexte'):
        h += f'        <p class="contexte">{e["contexte"]}</p>\n'
    if e.get('info'):
        h += f'        <div class="info"><h4>Bon à savoir</h4><p>{e["info"]}</p></div>\n'
    h += '        <ol class="questions">' + ''.join(f'<li>{q}</li>' for q in e['questions']) + '</ol>\n'
    h += '        <div class="aide"><ol>' + ''.join(f'<li>{escape(a, quote=False)}</li>' for a in e['aide']) + '</ol></div>\n'
    h += f'        <div class="py" data-mode="script" data-attendus="{e["attendus"]}">\n'
    h += f'          <textarea class="py-code">{escape(code, quote=False)}</textarea>\n'
    h += f'          <script type="text/x-python" class="py-check">{COMMUN}{e["check"]}          </script>\n'
    h += '        </div>\n'
    h += '        <p class="valider-prof"><button class="pp-btn discret" type="button" data-deverrouiller>🔓 Valider l\'étape (code du professeur)</button></p>\n'
    h += '      </article>\n'
    return h

def zone():
    h = DEBUT + '\n'
    for niv, titre, texte in NIVEAUX:
        h += f'    <div class="niveau {niv}" id="niv-{niv}" hidden>\n'
        h += f'      <p class="entete-niv"><b>{titre}.</b> {texte}</p>\n'
        for tp, etapes in ((11, TP11), (12, TP12)):
            h += f'      <div data-tp="{tp}" hidden>\n'
            for e in etapes:
                h += etape_html(tp, e, niv)
            h += '      </div>\n'
        h += '    </div>\n'
    return h + '    ' + FIN

if __name__ == '__main__':
    s = PAGE.read_text(encoding='utf-8')
    a, b = s.index(DEBUT), s.index(FIN) + len(FIN)
    s = s[:a] + zone() + s[b:]
    open(PAGE, 'w', encoding='utf-8', newline='').write(s)
    print('zone réécrite :', sum(len(x) for x in (TP11, TP12)) * 3, 'étapes')
