# Vidéo d'essai SIMULÉE du TP11 (analyse d'un plongeon) : une figurine lâchée au-dessus d'un
# aquarium, avec une règle de 20 cm pour l'étalonnage. Sert à essayer l'outil de pointage sans
# tournage, et aux groupes dont la vidéo a échoué. Rien n'est filmé : tout est calculé ici.
#
# Lancer depuis ce dossier :  python generer_video_essai.py
# Produit : essai-plongeon.mp4 (H.264, lisible sur iPad) et valeurs-simulees.txt (la vérité
# du modèle, pour contrôler un pointage). Demande Pillow, numpy et ffmpeg dans le PATH.
#
# Modèle (valeurs choisies pour un ordre de grandeur plausible, pas mesurées) :
#   figurine de masse m = 15 g, masse volumique 1100 kg/m³, hauteur 6 cm ;
#   lâchée sans vitesse, son centre 25 cm au-dessus de la surface ;
#   dans l'air : chute libre ; dans l'eau, au prorata de la partie immergée :
#   poussée d'Archimède et frottement quadratique F = k v², k = ½ ρ Cd S
#   (ρ = 1000 kg/m³, Cd = 0,9, S = 6 cm², figurine entrant pieds en avant).
import subprocess
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = pathlib.Path(__file__).resolve().parent
SORTIE = ICI / 'essai-plongeon.mp4'

FPS = 60
LARG, HAUT = 540, 960
PX_PAR_M = 1100.0
Y_SURFACE_PX = 420           # ordonnée de la surface de l'eau dans l'image
X_CENTRE_PX = 300            # abscisse de la figurine

g, m, rho_obj, rho_eau = 9.81, 0.015, 1100.0, 1000.0
H_OBJ = 0.06
k = 0.5 * rho_eau * 0.9 * 6e-4
V_obj = m / rho_obj
y0 = 0.25                    # centre au-dessus de la surface (m)
IMMOBILE = 8                 # images avant le lâcher
DUREE = 1.25                 # s, après le lâcher

def fraction_immergee(y):
    bas = y - H_OBJ / 2
    return float(np.clip((0 - bas) / H_OBJ, 0, 1))

# intégration fine (pas 0,1 ms), échantillonnée à 60 images par seconde
dt = 1e-4
y, v, temps = y0, 0.0, 0.0
traj = []
n_tot = IMMOBILE + int(DUREE * FPS) + 1
prochain = 0
for i in range(n_tot):
    if i < IMMOBILE:
        traj.append((i, y0, 0.0))
        continue
    t_cible = (i - IMMOBILE) / FPS
    while temps < t_cible - 1e-12:
        f = fraction_immergee(y)
        a = -g + f * (rho_eau * V_obj * g / m) - f * (k / m) * v * abs(v)
        v += a * dt
        y += v * dt
        temps += dt
    traj.append((i, y, v))

def police(taille):
    for nom in ('arialbd.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()

F_PETITE, F_TITRE = police(15), police(18)

def fond():
    im = Image.new('RGB', (LARG, HAUT), (226, 228, 222))
    d = ImageDraw.Draw(im)
    for yy in range(0, HAUT, 4):                          # mur légèrement dégradé
        c = 226 - yy // 60
        d.line([(0, yy), (LARG, yy)], fill=(c, c + 2, c - 4), width=4)
    # aquarium
    g0, g1 = 150, 470
    d.rectangle([g0, Y_SURFACE_PX - 90, g1, HAUT - 40], outline=(90, 110, 120), width=6)
    d.rectangle([g0 + 3, Y_SURFACE_PX, g1 - 3, HAUT - 43], fill=(150, 196, 220))
    for yy in range(Y_SURFACE_PX, HAUT - 43, 6):          # l'eau fonce avec la profondeur
        c = int((yy - Y_SURFACE_PX) / 12)
        d.line([(g0 + 3, yy), (g1 - 3, yy)], fill=(150 - c, 196 - c, 220 - c // 2), width=6)
    d.line([(g0 + 3, Y_SURFACE_PX), (g1 - 3, Y_SURFACE_PX)], fill=(60, 120, 170), width=3)
    # règle de 20 cm, verticale, à gauche de l'aquarium
    rx, haut_r = 70, Y_SURFACE_PX - 120
    long_px = int(0.20 * PX_PAR_M)
    d.rectangle([rx, haut_r - 10, rx + 46, haut_r + long_px + 10], fill=(244, 214, 82), outline=(120, 100, 30), width=2)
    for cm in range(21):
        yy = haut_r + int(cm * PX_PAR_M / 100)
        l = 22 if cm % 5 == 0 else 12
        d.line([(rx, yy), (rx + l, yy)], fill=(30, 30, 30), width=2)
        if cm % 5 == 0:
            d.text((rx + 26, yy - 8), str(cm), fill=(30, 30, 30), font=F_PETITE)
    d.text((rx - 4, haut_r + long_px + 18), 'règle\n20 cm', fill=(40, 40, 40), font=F_PETITE)
    d.text((16, 14), 'VIDÉO SIMULÉE · 60 images/s', fill=(90, 90, 90), font=F_TITRE)
    return im

def figurine(d, cx, cy):
    h = H_OBJ * PX_PAR_M                                  # 66 px
    haut = cy - h / 2
    tete = h * 0.26
    d.ellipse([cx - tete / 2, haut, cx + tete / 2, haut + tete], fill=(246, 206, 160), outline=(80, 60, 40), width=2)
    d.rectangle([cx - 13, haut + tete, cx + 13, haut + h * 0.62], fill=(200, 50, 45), outline=(80, 30, 30), width=2)
    d.rectangle([cx - 12, haut + h * 0.62, cx - 1, cy + h / 2], fill=(40, 70, 150))
    d.rectangle([cx + 1, haut + h * 0.62, cx + 12, cy + h / 2], fill=(40, 70, 150))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255), outline=(0, 0, 0), width=2)  # repère au centre

def bulles(d, i_entree, i, cx):
    if i_entree is None or i < i_entree:
        return
    rng = np.random.default_rng(i_entree)
    pos = rng.uniform(-30, 30, 14)
    for j, dx in enumerate(pos):
        age = i - i_entree - j * 0.3
        if 0 < age < 22:
            yy = Y_SURFACE_PX + 10 + 40 * np.exp(-age / 10) * (1 + j % 3) - age * 2
            r = 2 + j % 3
            d.ellipse([cx + dx - r, yy - r, cx + dx + r, yy + r], outline=(235, 245, 250), width=1)

base = fond()
i_entree = next((i for i, y, v in traj if y - H_OBJ / 2 < 0), None)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{LARG}x{HAUT}',
       '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p',
       '-profile:v', 'main', '-movflags', '+faststart', str(SORTIE)]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i, y, v in traj:
    im = base.copy()
    d = ImageDraw.Draw(im)
    cy = Y_SURFACE_PX - y * PX_PAR_M
    figurine(d, X_CENTRE_PX, cy)
    bulles(d, i_entree, i, X_CENTRE_PX)
    if y - H_OBJ / 2 < 0:                                # la partie immergée est vue à travers l'eau
        voile = Image.new('RGB', (LARG, HAUT), (150, 196, 220))
        masque = Image.new('L', (LARG, HAUT), 0)
        ImageDraw.Draw(masque).rectangle([153, Y_SURFACE_PX + 2, 467, HAUT - 43], fill=70)
        im = Image.composite(voile, im, masque)
    proc.stdin.write(im.tobytes())
proc.stdin.close()
proc.wait()

with open(ICI / 'valeurs-simulees.txt', 'w', encoding='utf-8', newline='\n') as f:
    f.write('# image (1 = première) ; t (s, 0 au lâcher) ; y du centre (m, 0 à la surface, vers le haut) ; vy (m/s)\n')
    f.write(f'# {PX_PAR_M:.0f} px/m ; surface à y_px = {Y_SURFACE_PX} ; règle de 20 cm = {int(0.2 * PX_PAR_M)} px\n')
    for i, y, v in traj:
        f.write(f'{i + 1};{(i - IMMOBILE) / FPS:.4f};{y:.4f};{v:.3f}\n')
print(SORTIE, SORTIE.stat().st_size // 1024, 'Ko', len(traj), 'images ; entrée dans l\'eau à l\'image', (i_entree or 0) + 1)
