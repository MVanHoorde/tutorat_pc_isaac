# Banc du pointage vidéo (Playwright Python, Chrome de bureau pour le H.264).
# Lancer depuis Tutorat/ :  python outils/pointage/essai/banc.py
# Sert la page en local, pointe la vidéo simulée aux positions vraies du modèle,
# compare le tableau à valeurs-simulees.txt, passe le test, exécute le niveau ECE (partie A).
import threading, http.server, functools, pathlib, sys, re
from playwright.sync_api import sync_playwright

RACINE = pathlib.Path(__file__).resolve().parents[3]          # Tutorat/
ICI = pathlib.Path(__file__).resolve().parent
SORTIES = ICI / 'captures'
SORTIES.mkdir(exist_ok=True)

class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(Muet, directory=str(RACINE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()

verite = []
for l in (ICI / 'valeurs-simulees.txt').read_text(encoding='utf-8').splitlines():
    if l.startswith('#'):
        continue
    i, t, y, v = l.split(';')
    verite.append((int(i) - 1, float(t), float(y)))
PX, YS, XC = 1100.0, 420, 300

erreurs = []
with sync_playwright() as p:
    nav = p.chromium.launch(channel='chrome')
    page = nav.new_page(viewport={'width': 1280, 'height': 1000})
    page.on('pageerror', lambda e: erreurs.append(str(e)))
    page.on('console', lambda m: m.type == 'error' and erreurs.append(m.text))
    page.on('dialog', lambda d: d.accept())
    page.goto('http://127.0.0.1:8765/outils/pointage/index.html?video=essai')
    page.click('#bFichiers'); page.click('#bEssai')
    page.wait_for_selector('#curseur:not([hidden])', timeout=15000)
    page.wait_for_timeout(500)

    def toucher(xv, yv):
        page.eval_on_selector('canvas.calque', '(c, y) => { const r = c.getBoundingClientRect(); const cy = r.top + y * r.width / c.width; if (cy < 80 || cy > innerHeight - 80) window.scrollBy({top: cy - innerHeight / 2, behavior: "instant"}); }', yv)
        r = page.eval_on_selector('canvas.calque', 'c => { const r = c.getBoundingClientRect(); return [r.left, r.top, r.width / c.width] }')
        page.mouse.click(r[0] + xv * r[2], r[1] + yv * r[2])

    # étalon : règle de 20 cm, graduation 0 à y = 300 px, 20 à y = 520 px
    page.click('#bEchelle'); toucher(80, 300); toucher(80, 520)
    page.fill('#longueur', '0,20')
    page.click('#bOrigine'); toucher(XC, YS)
    # lâcher à l'image d'indice 8 : t = 0 ; pointage une image sur deux
    print('étalonnage :', page.evaluate('JSON.stringify([etat.echelle, etat.origine, etat.mode])'), page.eval_on_selector('canvas.calque','c=>JSON.stringify(c.getBoundingClientRect())'))
    page.select_option('#pas', '2')
    page.evaluate('allerA(8)'); page.wait_for_timeout(300)
    page.click('#bPointer')
    pointes = []
    for k, t, y in verite[8:70:2]:
        st = page.evaluate('[etat.image, enRecherche, etat.mode, etat.points.size, etat.nImages]')
        if st[0] != k: print('attendu', k, 'état', st); break
        toucher(XC, YS - y * PX)
        pointes.append((k, t, y))
    page.click('#bPointer')
    page.wait_for_timeout(300)
    lignes = page.eval_on_selector_all('#tablePy tbody tr', 'rs => rs.map(r => [...r.children].map(c => c.textContent))')
    ecart = 0
    for (k, t, y), l in zip(pointes, lignes):
        ecart = max(ecart, abs(float(l[0]) - t), abs(float(l[2]) - y))
    print('points :', len(lignes), '/', len(pointes), '; écart max t ou y :', round(ecart, 4))
    page.locator('#atelier').screenshot(path=str(SORTIES / 'pointage.png'))

    # test de positionnement : tout juste -> au-delà
    page.click('#bTest')
    bonnes = page.evaluate('QUESTIONS.map(q => q.bonne)')
    for b in bonnes:
        page.locator('#testQuestion .opts button').nth(b).click()
        page.locator('#testQuestion .btn.prim').click()
    print('bilan :', page.inner_text('#testBilan').split('\n')[0])
    # niveau ECE, partie A : dt et y tapés au clavier
    page.click('.carte-niv.ece')
    page.wait_for_selector('#niv-ece .cm-content', timeout=20000)
    ys = ', '.join(l[2] for l in lignes)
    cm = page.locator('#tp-ece-a .cm-content')
    cm.click()
    page.keyboard.press('Control+a'); page.keyboard.press('Delete')
    code = ("import matplotlib.pyplot as plt\n" f"dt = {2/60}\n" f"y = [{ys}]\n" "t = []\n" "for i in range(len(y)):\n"
            "t.append(i * dt)\n")
    page.keyboard.type(code)
    page.keyboard.press('Shift+Tab')   # sortir du bloc for (indentation automatique)
    page.keyboard.type("plt.plot(t, y, 'b+')\nplt.show()\n")
    page.wait_for_selector('.pp-statut[data-etat="pret"]', timeout=120000)
    page.click('#tp-ece-a .pp-btn.lancer')
    try:
        page.wait_for_selector('#tp-ece-a .py-reussites:not([hidden])', timeout=60000)
    except Exception:
        print('CODE :', page.evaluate("document.querySelector('#tp-ece-a .py').ppVue.state.doc.toString()"))
        print('SORTIE :', page.inner_text('#tp-ece-a .py-sortie'))
    page.wait_for_timeout(1500)
    print('vérifications A :', page.inner_text('#tp-ece-a .py-reussites').replace('\n', ' | '))
    page.locator('#tp-ece-a').screenshot(path=str(SORTIES / 'python-a.png'))

    # parties B, C (ECE et confirmé) et A (au-delà) : code de solution injecté, vérifications lues
    def entete(numpy):
        y = '[' + ys + ']'
        return f"import numpy as np\nimport matplotlib.pyplot as plt\ndt = {2/60}\ny = np.array({y})\nt = np.arange(len(y)) * dt\ng = 9.81\n" if numpy else f"import matplotlib.pyplot as plt\ndt = {2/60}\ny = {y}\ng = 9.81\nt = [i * dt for i in range(len(y))]\n"
    SOL = {
      'tp-ece-b': entete(False) + "vy = [(y[i + 1] - y[i]) / dt for i in range(len(y) - 1)]\ntv = t[:-1]\nay = [(vy[i + 1] - vy[i]) / dt for i in range(len(vy) - 1)]\namax = max(abs(a) for a in ay)\nprint('|a| maximale :', round(amax, 1), 'm/s², soit', round(amax / g, 1), 'g')\n",
      'tp-ece-c': entete(False) + "vy = [(y[i + 1] - y[i]) / dt for i in range(len(y) - 1)]\ntv = t[:-1]\nm = 0.015\nEc = [0.5 * m * v ** 2 for v in vy]\nEpp = [m * g * y[i] for i in range(len(vy))]\nEm = [Ec[i] + Epp[i] for i in range(len(vy))]\nplt.plot(tv, Em)\nplt.show()\n",
      'tp-ece-d': entete(False) + "vy = [(y[i + 1] - y[i]) / dt for i in range(len(y) - 1)]\nx = [0] * len(y)\nplt.quiver(x[:-1], y[:-1], [0] * len(vy), vy, angles='xy', scale_units='xy', scale=10)\nplt.show()\n",
      'tp-conf-b': entete(True) + "vy = (y[2:] - y[:-2]) / (t[2:] - t[:-2])\ntv = t[1:-1]\nay = (vy[2:] - vy[:-2]) / (tv[2:] - tv[:-2])\namax = np.max(np.abs(ay))\nprint(amax / g)\n",
      'tp-conf-c': entete(True) + "vy = (y[2:] - y[:-2]) / (t[2:] - t[:-2])\ntv = t[1:-1]\nm = 0.015\nEc = 0.5 * m * vy ** 2\nEpp = m * g * y[1:-1]\nEm = Ec + Epp\n",
      'tp-conf-d': entete(True) + "vy = (y[2:] - y[:-2]) / (t[2:] - t[:-2])\ntv = t[1:-1]\nay = (vy[2:] - vy[:-2]) / (tv[2:] - tv[:-2])\nx = np.zeros(len(y))\nplt.quiver(x[1:-1], y[1:-1], np.zeros(len(vy)), vy, scale=10)\nplt.quiver(x[2:-2], y[2:-2], np.zeros(len(ay)), ay, scale=300)\nplt.show()\n",
      'tp-sup-a': entete(True) + "def derivee(t, f):\n    return t[1:-1], (f[2:] - f[:-2]) / (t[2:] - t[:-2])\ntv, vy = derivee(t, y)\nta, ay = derivee(tv, vy)\nfig, (g1, g2, g3) = plt.subplots(1, 3)\ng1.plot(t, y)\ng2.plot(tv, vy)\ng3.plot(ta, ay)\nplt.show()\n",
      'tp-sup-b': entete(True) + "air = y > 0\ncoef = np.polyfit(t[air], y[air], 2)\na_air = 2 * coef[0]\nprint(a_air)\n",
      'tp-sup-c': entete(True) + "def derivee(t, f):\n    return t[1:-1], (f[2:] - f[:-2]) / (t[2:] - t[:-2])\nm = 0.015\ntv, vy = derivee(t, y)\nEc = 0.5 * m * vy ** 2\nEpp = m * g * y[1:-1]\nEm = Ec + Epp\ntP, P = derivee(tv, Em)\nFy = P / vy[1:-1]\nprint(round(np.max(Fy) / (m * g), 1), 'fois le poids')\n",
    }
    for exo, code in SOL.items():
        page.evaluate("([id, code]) => { const v = document.querySelector('#' + id + ' .py').ppVue; v.dispatch({changes: {from: 0, to: v.state.doc.length, insert: code}}); document.querySelector('#' + id + ' .pp-btn.lancer').click(); }", [exo, code])
        try:
            page.wait_for_function("id => !document.querySelector('#' + id + ' .py-reussites').hidden || document.querySelector('#' + id + ' .py-verdict')", arg=exo, timeout=60000)
        except Exception:
            pass
        page.wait_for_timeout(800)
        r = page.inner_text('#' + exo + ' .py-reussites') if page.locator('#' + exo + ' .py-reussites').count() else ''
        sortie = page.evaluate("id => document.querySelector('#' + id + ' .py-sortie').textContent", exo)
        print(exo, '→', ' | '.join(l for l in r.split('\n') if l.strip()), '|| sortie :', sortie.strip()[:160].replace('\n', ' / '))

    # ---------- verrou de la vidéo de secours, sans session Résonance
    p2 = nav.new_page(viewport={'width': 1280, 'height': 900})
    p2.goto('http://127.0.0.1:8765/outils/pointage/index.html')
    p2.wait_for_timeout(800)
    print('secours sans connexion :', p2.evaluate("[document.getElementById('bEssai').disabled, document.getElementById('bEssai').textContent]"))
    # ---------- TP12 : solutions injectées sur une parabole exacte
    p2.goto('http://127.0.0.1:8765/outils/pointage/index.html?tp=12')
    p2.on('pageerror', lambda e: erreurs.append('TP12 : ' + str(e)))
    print('TP12 :', p2.inner_text('#titreTP'), '| onglet :', p2.evaluate("document.getElementById('ongletTP12').getAttribute('aria-current')"),
          '| blocs TP11 masqués :', p2.evaluate("[...document.querySelectorAll('[data-tp=\"11\"]')].every(b => b.hidden)"))
    p2.click('#bTest')
    for b in p2.evaluate('QUESTIONS.map(q => q.bonne)'):
        p2.locator('#testQuestion .opts button').nth(b).click(); p2.locator('#testQuestion .btn.prim').click()
    p2.click('.carte-niv.ece')
    p2.wait_for_selector('#tp12-ece-a .cm-content', timeout=30000)
    p2.wait_for_selector('.pp-statut[data-etat="pret"]', timeout=120000)
    n = 20; dt = 0.04
    xs = ', '.join(f'{0.1 + 2.5 * i * dt:.4f}' for i in range(n)); yv = ', '.join(f'{1 + 3 * i * dt - 4.905 * (i * dt) ** 2:.4f}' for i in range(n))
    L = f"dt = {dt}\nx = [{xs}]\ny = [{yv}]\ng = 9.81\nt = [i * dt for i in range(len(x))]\n"
    N = f"import numpy as np\nimport matplotlib.pyplot as plt\ndt = {dt}\nx = np.array([{xs}])\ny = np.array([{yv}])\nt = np.arange(len(x)) * dt\ng = 9.81\n"
    V1 = "vx = [(x[i + 1] - x[i]) / dt for i in range(len(x) - 1)]\nvy = [(y[i + 1] - y[i]) / dt for i in range(len(y) - 1)]\ntv = t[:-1]\n"
    VC = "vx = (x[2:] - x[:-2]) / (t[2:] - t[:-2])\nvy = (y[2:] - y[:-2]) / (t[2:] - t[:-2])\ntv = t[1:-1]\n"
    DER = "def derivee(t, f):\n    return t[1:-1], (f[2:] - f[:-2]) / (t[2:] - t[:-2])\n"
    SOL12 = {
      'tp12-ece-a': "import matplotlib.pyplot as plt\n" + L + "plt.plot(x, y, 'b+')\nplt.show()\n",
      'tp12-ece-b': "import matplotlib.pyplot as plt\n" + L + V1 + "ay = [(vy[i + 1] - vy[i]) / dt for i in range(len(vy) - 1)]\nprint(sum(ay) / len(ay))\n",
      'tp12-ece-c': "import matplotlib.pyplot as plt\n" + L + V1 + "plt.quiver(x[:-1], y[:-1], vx, vy)\nplt.show()\n",
      'tp12-ece-d': "import matplotlib.pyplot as plt\n" + L + V1 + "m = 0.058\nEc = [0.5 * m * (vx[i] ** 2 + vy[i] ** 2) for i in range(len(vx))]\nEpp = [m * g * y[i] for i in range(len(vx))]\n",
      'tp12-conf-a': N + "plt.plot(x, y, 'b+')\nplt.show()\n",
      'tp12-conf-b': N + VC + "a = np.polyfit(tv, vy, 1)[0]\nprint(a)\n",
      'tp12-conf-c': N + VC + "ax = (vx[2:] - vx[:-2]) / (tv[2:] - tv[:-2])\nay = (vy[2:] - vy[:-2]) / (tv[2:] - tv[:-2])\nplt.quiver(x[1:-1], y[1:-1], vx, vy)\nplt.quiver(x[2:-2], y[2:-2], ax, ay)\nplt.show()\n",
      'tp12-conf-d': N + VC + "m = 0.058\nEc = 0.5 * m * (vx ** 2 + vy ** 2)\nEpp = m * g * y[1:-1]\nEm = Ec + Epp\n",
      'tp12-sup-a': N + DER + "tv, vx = derivee(t, x)\ntv, vy = derivee(t, y)\nfig, ((g1, g2), (g3, g4)) = plt.subplots(2, 2)\ng1.plot(t, x)\ng2.plot(t, y)\ng3.plot(tv, vx)\ng4.plot(tv, vy)\nplt.show()\n",
      'tp12-sup-b': N + "cx = np.polyfit(t, x, 1)\ncy = np.polyfit(t, y, 2)\nv0x = cx[0]\nv0y = cy[1]\ng_mes = -2 * cy[0]\nalpha = np.degrees(np.arctan2(v0y, v0x))\nprint(np.hypot(v0x, v0y), alpha, g_mes)\n",
      'tp12-sup-c': N + DER + "m = 0.058\ntv, vx = derivee(t, x)\ntv, vy = derivee(t, y)\nEc = 0.5 * m * (vx ** 2 + vy ** 2)\nEpp = m * g * y[1:-1]\nEm = Ec + Epp\nprint(round(100 * (np.max(Em) - np.min(Em)) / np.mean(Em), 2), '%')\n",
    }
    for exo, code in SOL12.items():
        p2.evaluate("([id, code]) => { const v = document.querySelector('#' + id + ' .py').ppVue; v.dispatch({changes: {from: 0, to: v.state.doc.length, insert: code}}); document.querySelector('#' + id + ' .pp-btn.lancer').click(); }", [exo, code])
        try:
            p2.wait_for_function("id => !document.querySelector('#' + id + ' .py-reussites').hidden || document.querySelector('#' + id + ' .py-verdict')", arg=exo, timeout=60000)
        except Exception:
            pass
        p2.wait_for_timeout(800)
        r = p2.inner_text('#' + exo + ' .py-reussites')
        so = p2.evaluate("id => document.querySelector('#' + id + ' .py-sortie').textContent", exo)
        print(exo, '→', ' | '.join(l for l in r.split('\n') if l.strip()), '|| sortie :', so.strip()[:120].replace('\n', ' / '))
    # largeur téléphone : pas de défilement horizontal
    page.set_viewport_size({'width': 390, 'height': 844}); page.wait_for_timeout(400)
    print('largeur 390 : scrollWidth =', page.evaluate('document.documentElement.scrollWidth'))
    nav.close()
srv.shutdown()
print('erreurs JS :', erreurs or 'aucune')
