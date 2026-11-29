# Banc du pointage vidéo (Playwright Python, Chrome de bureau pour le H.264).
# Lancer depuis Tutorat/ :  python outils/pointage/essai/banc.py CODE_DU_PROFESSEUR
# 1. pointe la vidéo simulée aux positions vraies (pas de 2) et compare le tableau à valeurs-simulees.txt ;
# 2. vérifie Δt constant et le verrouillage de la navigation pendant le pointage ;
# 3. passe le test (réponses mélangées), tape l'étape A, vérifie l'ouverture de l'étape B avec le code repris ;
# 4. recharge la page : pointage, niveau et code doivent revenir ;
# 5. injecte une solution dans chaque étape des trois niveaux des deux TP et lit les vérifications ;
# 6. TP12 fermé avant le 2/12/2026 10 h, ouvert par le code du professeur ; largeur 390 px.
import threading, http.server, functools, pathlib, sys
from playwright.sync_api import sync_playwright

RACINE = pathlib.Path(__file__).resolve().parents[3]          # Tutorat/
ICI = pathlib.Path(__file__).resolve().parent
SORTIES = ICI / 'captures'
SORTIES.mkdir(exist_ok=True)
CODE_PROF = sys.argv[1] if len(sys.argv) > 1 else ''          # le code du professeur n'est pas écrit ici (dépôt public)

class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(Muet, directory=str(RACINE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:8765/outils/pointage/index.html'

verite = []
for l in (ICI / 'valeurs-simulees.txt').read_text(encoding='utf-8').splitlines():
    if l.startswith('#'): continue
    i, t, y, v = l.split(';')
    verite.append((int(i) - 1, float(t), float(y)))
PX, YS, XC = 1100.0, 420, 300
erreurs = []

def injecter(pg, exo, code):
    pg.evaluate("([id, code]) => { const ex = document.getElementById(id); ex.hidden = false; const v = ex.querySelector('.py').ppVue; v.dispatch({changes: {from: 0, to: v.state.doc.length, insert: code}}); ex.querySelector('.pp-btn.lancer').click(); }", [exo, code])
    try:
        pg.wait_for_function("id => !document.querySelector('#' + id + ' .py-reussites').hidden || document.querySelector('#' + id + ' .py-verdict')", arg=exo, timeout=90000)
    except Exception:
        pass
    pg.wait_for_timeout(600)
    r = pg.inner_text('#' + exo + ' .py-reussites')
    so = pg.evaluate("id => document.querySelector('#' + id + ' .py-sortie').textContent", exo)
    return ' | '.join(l for l in r.split('\n') if l.strip()), so.strip()[:120].replace('\n', ' / ')

def passer_test(pg):
    pg.click('#bTest')
    for _ in range(8):
        bonne = pg.evaluate('QUESTIONS[numQ].bonne')
        pg.locator(f'#testQuestion .opts button[data-i="{bonne}"]').click()
        pg.locator('#testQuestion .btn.prim').click()

with sync_playwright() as p:
    nav = p.chromium.launch(channel='chrome')
    ctx = nav.new_context(viewport={'width': 1280, 'height': 1000})
    page = ctx.new_page()
    page.on('pageerror', lambda e: erreurs.append(str(e)))
    page.on('console', lambda m: m.type == 'error' and erreurs.append(m.text))
    page.on('dialog', lambda d: d.accept(CODE_PROF) if d.type == 'prompt' else d.accept())
    page.goto(URL + '?video=essai')
    page.click('#bFichiers'); page.click('#bEssai')
    page.wait_for_selector('#curseur:not([hidden])', timeout=15000)
    page.wait_for_timeout(500)

    def toucher(xv, yv):
        page.eval_on_selector('canvas.calque', '(c, y) => { const r = c.getBoundingClientRect(); const cy = r.top + y * r.width / c.width; if (cy < 80 || cy > innerHeight - 80) window.scrollBy({top: cy - innerHeight / 2, behavior: "instant"}); }', yv)
        r = page.eval_on_selector('canvas.calque', 'c => { const r = c.getBoundingClientRect(); return [r.left, r.top, r.width / c.width] }')
        page.mouse.click(r[0] + xv * r[2], r[1] + yv * r[2])

    page.click('#bEchelle'); toucher(80, 300); toucher(80, 520)
    page.fill('#longueur', '0,20')
    page.click('#bOrigine'); toucher(XC, YS)
    page.select_option('#pas', '2')
    page.evaluate('allerA(8)'); page.wait_for_timeout(300)
    page.click('#bPointer')
    print('navigation pendant le pointage :', 'bloquée' if page.evaluate("['bM1','bP1','curseur','pas'].every(i => document.getElementById(i).disabled)") else 'LIBRE')
    pointes = []
    for k, t, y in verite[8:70:2]:
        st = page.evaluate('[etat.image, enRecherche]')
        if st[0] != k: print('attendu', k, 'état', st); break
        toucher(XC, YS - y * PX)
        pointes.append((k, t, y))
    page.click('#bPointer')
    page.wait_for_timeout(300)
    lignes = page.eval_on_selector_all('#tablePy tbody tr', 'rs => rs.map(r => [...r.children].map(c => c.textContent))')
    ecart = max(max(abs(float(l[0]) - t), abs(float(l[2]) - y)) for (k, t, y), l in zip(pointes, lignes))
    dts = {round(float(lignes[i + 1][0]) - float(lignes[i][0]), 6) for i in range(len(lignes) - 1)}
    print('points :', len(lignes), '/', len(pointes), '; écart max t ou y :', round(ecart, 4), '; écarts de temps distincts :', dts)
    print('pas verrouillé après le premier point :', page.evaluate("document.getElementById('pas').disabled"))
    page.locator('#atelier').screenshot(path=str(SORTIES / 'pointage.png'))

    # test, puis étape A tapée au clavier, puis ouverture de l'étape B
    passer_test(page)
    print('bilan :', page.inner_text('#testBilan').split('\n')[0])
    page.click('.carte-niv.ece')
    page.wait_for_selector('#tp11-ece-a .cm-content', timeout=30000)
    print('étapes visibles au départ :', page.evaluate("etapesDe('ece').map(e => e.hidden ? '·' : e.dataset.etape).join('')"))
    ys = ', '.join(l[2] for l in lignes)
    page.locator('#tp11-ece-a .cm-content').click()
    page.keyboard.press('Control+a'); page.keyboard.press('Delete')
    page.keyboard.type("import matplotlib.pyplot as plt\n" f"dt = {2/60}\n" f"y = [{ys}]\n" "t = []\n" "for i in range(len(y)):\n" "t.append(i * dt)\n")
    page.keyboard.press('Shift+Tab')
    page.keyboard.type("plt.plot(t, y, 'b+')\nplt.show()\n")
    page.wait_for_selector('.pp-statut[data-etat="pret"]', timeout=120000)
    page.click('#tp11-ece-a .pp-btn.lancer')
    page.wait_for_function("!document.getElementById('tp11-ece-b').hidden", timeout=90000)
    debutB = page.evaluate("codeDe(document.getElementById('tp11-ece-b'))")
    print('étape B ouverte ; son code commence par le code A :', debutB.startswith('import matplotlib.pyplot as plt\ndt = '), '; et contient la partie B :', 'Étape 7' in debutB)

    # rechargement : tout doit revenir
    page.wait_for_timeout(1500)
    page.reload()
    page.wait_for_function("etat.points.size > 0", timeout=30000)
    page.wait_for_function("document.getElementById('tp11-ece-b') && !document.getElementById('tp11-ece-b').hidden && codeDe(document.getElementById('tp11-ece-b')).length > 0", timeout=60000)
    print('après rechargement : points', page.evaluate('etat.points.size'), '; niveau', page.evaluate('niveauOuvert'),
          '; étape A validée', page.evaluate("document.getElementById('tp11-ece-a').classList.contains('validee')"),
          '; code B retrouvé', page.evaluate("codeDe(document.getElementById('tp11-ece-b')).startsWith('import matplotlib')"))

    # solutions injectées, trois niveaux (les vérifications sont communes)
    L = f"import matplotlib.pyplot as plt\ndt = {2/60}\ny = [{ys}]\nt = [i * dt for i in range(len(y))]\n"
    V = "g = 9.81\nvy = [(y[i + 1] - y[i]) / dt for i in range(len(y) - 1)]\ntv = t[:-1]\n"
    SOL11 = {
      'a': L + "plt.plot(t, y, 'b+')\nplt.show()\n",
      'b': L + V + "ay = [(vy[i + 1] - vy[i]) / dt for i in range(len(vy) - 1)]\namax = max(abs(a) for a in ay)\nprint(amax, amax / g)\n",
      'c': L + V + "m = 0.015\nEc = [0.5 * m * v ** 2 for v in vy]\nEpp = [m * g * y[i] for i in range(len(vy))]\nEm = [Ec[i] + Epp[i] for i in range(len(vy))]\nplt.plot(tv, Em)\nplt.show()\n",
      'd': L + V + "x = [0] * len(y)\nplt.quiver(x[:-1], y[:-1], [0] * len(vy), vy)\nplt.show()\n",
    }
    for niv in ('ece', 'confirme', 'audela'):
        page.evaluate(f"ouvrirNiveau('{niv}')"); page.wait_for_timeout(400)
        for e, code in SOL11.items():
            r, so = injecter(page, f'tp11-{niv}-{e}', code)
            print(f'tp11-{niv}-{e} →', r, '|| sortie :', so)
    page.set_viewport_size({'width': 1024, 'height': 768})
    page.evaluate("partager('petit')"); page.wait_for_timeout(300)
    page.screenshot(path=str(SORTIES / 'ecran-partage.png'))
    page.evaluate("partager(null)")

    # TP12 : fermé avant le 2/12, ouvert par le code
    p2 = ctx.new_page()
    p2.on('pageerror', lambda e: erreurs.append('TP12 : ' + str(e)))
    p2.on('dialog', lambda d: d.accept(CODE_PROF) if d.type == 'prompt' else d.accept())
    p2.goto(URL + '?tp=12'); p2.wait_for_timeout(800)
    print('TP12 avant le 2/12 : fermé =', p2.evaluate("document.body.classList.contains('tp-ferme')"), '; onglet TP12 masqué =', p2.evaluate("document.getElementById('ongletTP12').hidden"))
    p2.click('#bCodeTP12'); p2.wait_for_timeout(500)
    print('TP12 après le code : fermé =', p2.evaluate("document.body.classList.contains('tp-ferme')"), '| titre :', p2.inner_text('#titreTP'))
    passer_test(p2)
    p2.click('.carte-niv.ece')
    p2.wait_for_selector('#tp12-ece-a .cm-content', timeout=30000)
    print('TP12 : étapes visibles au départ :', p2.evaluate("etapesDe('ece').map(e => e.hidden ? '·' : e.dataset.etape).join('')"),
          '; encadré « pas de panique » masqué :', p2.evaluate("document.querySelector('.info[data-tp=\"11\"]').hidden"))
    p2.wait_for_selector('.pp-statut[data-etat="pret"]', timeout=120000)
    n = 20; dt = 0.04
    xs = ', '.join(f'{0.1 + 2.5 * i * dt:.4f}' for i in range(n)); yv = ', '.join(f'{1 + 3 * i * dt - 4.905 * (i * dt) ** 2:.4f}' for i in range(n))
    L = f"import matplotlib.pyplot as plt\ndt = {dt}\nx = [{xs}]\ny = [{yv}]\ng = 9.81\nt = [i * dt for i in range(len(x))]\n"
    V = "vx = [(x[i + 1] - x[i]) / dt for i in range(len(x) - 1)]\nvy = [(y[i + 1] - y[i]) / dt for i in range(len(y) - 1)]\ntv = t[:-1]\n"
    A = "ax = [(vx[i + 1] - vx[i]) / dt for i in range(len(vx) - 1)]\nay = [(vy[i + 1] - vy[i]) / dt for i in range(len(vy) - 1)]\n"
    SOL12 = {
      'a': L + "plt.plot(x, y, 'b+')\nplt.show()\n",
      'b': L + V + "plt.plot(tv, vx)\nplt.plot(tv, vy)\nplt.show()\n" + A + "print(sum(ay) / len(ay))\n",
      'c': L + V + A + "plt.quiver(x[:-1], y[:-1], vx, vy)\nplt.quiver(x[:-2], y[:-2], ax, ay)\nplt.show()\n",
      'd': L + V + "m = 0.058\nEc = [0.5 * m * (vx[i] ** 2 + vy[i] ** 2) for i in range(len(vx))]\nEpp = [m * g * y[i] for i in range(len(vx))]\nEm = [Ec[i] + Epp[i] for i in range(len(vx))]\nplt.plot(tv, Em)\nplt.show()\n",
    }
    for niv in ('ece', 'confirme', 'audela'):
        p2.evaluate(f"ouvrirNiveau('{niv}')"); p2.wait_for_timeout(400)
        for e, code in SOL12.items():
            r, so = injecter(p2, f'tp12-{niv}-{e}', code)
            print(f'tp12-{niv}-{e} →', r, '|| sortie :', so)
    p2.wait_for_timeout(6000)   # laisser la sauvegarde périodique enregistrer le TP12
    # TP12 le jour du TP (horloge simulée au 9/12/2026, 9 h) : le travail d'avant la séance est effacé
    p3 = ctx.new_page()
    p3.clock.set_fixed_time('2026-12-09T09:00:00+01:00')
    p3.goto(URL + '?tp=12'); p3.wait_for_timeout(2500)
    print('TP12 le jour du TP : niveau retrouvé =', p3.evaluate('niveauOuvert'), '| consigne :', p3.inner_text('#consigne')[:60])
    # TP11, vidéo de secours (code du professeur) : image 156, un point par image
    p4 = ctx.new_page()
    p4.on('dialog', lambda d: d.accept(CODE_PROF) if d.type == 'prompt' else d.accept())
    p4.goto(URL); p4.wait_for_timeout(800)
    p4.click('#bFichiers'); p4.click('#bCodeProf'); p4.wait_for_timeout(300)
    p4.click('#bFichiers'); p4.click('#bEssai')
    p4.wait_for_function('etat.image === 156', timeout=30000)
    print('TP11, vidéo de secours : image', p4.evaluate('etat.image'), '; pas', p4.evaluate('etat.pas'))
    page.set_viewport_size({'width': 390, 'height': 844}); page.wait_for_timeout(400)
    print('largeur 390 : scrollWidth =', page.evaluate('document.documentElement.scrollWidth'))
    nav.close()
srv.shutdown()
print('erreurs JS :', erreurs or 'aucune')
