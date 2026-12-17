import numpy as np
import pandas as pd
import matplotlib.patheffects as pe
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import PathPatch
from matplotlib.path import Path

# --- Cyberpunk / Matrix ranglari ---
BG = "#05070a"          # deyarli qora fon
TEXT = "#d7ffe4"        # och yashil-oq matn
TEXT_2 = "#3fa66a"      # xira yashil (o'q yozuvlari)
GRID = "#0f2a1a"        # juda xira panjara
RAIN = "#00ff41"        # matrix yomg'iri rangi

THEMES = {
    # chapdan o'ngga gradient: to'q -> neon
    "matrix": ["#003b12", "#00a82d", "#00ff41", "#b6ffcf"],
    "cyber":  ["#2b0a5e", "#7b2ff7", "#ff2bd6", "#00f0ff"],
    "synth":  ["#1a0b3d", "#ff2bd6", "#ff8a3d", "#ffe66d"],
}


def _bar_path(w, y0, h, rx, ry):
    """Chapi to'g'ri, o'ng burchaklari yumaloq to'rtburchak."""
    rx, ry = min(rx, w / 2), min(ry, h / 2)
    k = 0.5523
    y1 = y0 + h
    verts = [(0, y0), (w - rx, y0),
             (w - rx + k * rx, y0), (w, y0 + ry - k * ry), (w, y0 + ry),
             (w, y1 - ry),
             (w, y1 - ry + k * ry), (w - rx + k * rx, y1), (w - rx, y1),
             (0, y1), (0, y0)]
    codes = [Path.MOVETO, Path.LINETO,
             Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.LINETO,
             Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.LINETO, Path.CLOSEPOLY]
    return Path(verts, codes)


def _matrix_rain(fig, seed=7, cols=46, color=RAIN):
    """Fonda xira 'raqamli yomg'ir' (0/1 belgilar ustunlari)."""
    rng = np.random.default_rng(seed)
    chars = list("0101101001<>/\\|=+*#")
    for x in np.linspace(0.01, 0.99, cols):
        top = rng.uniform(0.3, 1.05)
        length = rng.integers(6, 18)
        for j in range(length):
            y = top - j * 0.032
            if y < -0.02:
                break
            alpha = 0.16 * (1 - j / length) + 0.02    # boshida yorqin, so'ng so'nadi
            fig.text(x, y, rng.choice(chars), color=color, alpha=alpha,
                     fontsize=8, family="monospace", ha="center", va="center",
                     zorder=0)


def cyber_barh(t, title="SYSTEM://DATA", subtitle="", fmt="{:,.0f}",
               theme="matrix", rain=True):
    t = t.sort_values()                       # eng kattasi tepada
    n = len(t)
    cmap = LinearSegmentedColormap.from_list(theme, THEMES[theme])
    neon = THEMES[theme][2]                   # porlash rangi

    plt.rcParams["font.family"] = "monospace"
    fig, ax = plt.subplots(figsize=(10, 0.6 * n + 1.8), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor("none")
    ax.set_zorder(2)                          # grafik yomg'ir ustida turadi
    if rain:
        _matrix_rain(fig)

    vmax = t.max()
    xmax = vmax * 1.15
    h = 0.58
    ax.set_yticks(range(n), [str(s).upper() for s in t.index])
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlim(0, xmax)

    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=10, labelcolor=TEXT, pad=10)
    ax.tick_params(axis="x", length=0, labelsize=8.5, labelcolor=TEXT_2)
    ax.xaxis.set_major_formatter(lambda x, _: fmt.format(x))
    ax.grid(axis="x", color=GRID, linewidth=1, linestyle=(0, (2, 3)), zorder=0)
    ax.set_axisbelow(True)

    # sarlavha: neon porlash bilan
    title_txt = fig.text(0.02, 0.965, title, fontsize=16, fontweight="bold",
                         color=neon, ha="left", va="top", zorder=5)
    title_txt.set_path_effects([pe.withStroke(linewidth=7, foreground=neon, alpha=0.18),
                                pe.Normal()])
    if subtitle:
        fig.text(0.02, 0.965 - 0.45 / fig.get_figheight(), "> " + subtitle + " _",
                 fontsize=9.5, color=TEXT_2, ha="left", va="top", zorder=5)

    fig.tight_layout(rect=(0, 0, 1, 1 - 0.8 / fig.get_figheight()))

    # burchaklar aniq doira bo'lishi uchun piksel -> data nisbati
    bbox = ax.get_window_extent()
    rad_px = 4 * fig.dpi / 72
    rx = rad_px * xmax / bbox.width
    ry = rad_px * (n + 0.4) / bbox.height

    # butun o'q bo'ylab bitta gradient: barning uzunligi rangni ham ko'rsatadi
    grad = np.linspace(0, 1, 512).reshape(1, -1)

    for i, (label, v) in enumerate(t.items()):
        path = _bar_path(v, i - h / 2, h, rx, ry)

        # neon porlash (glow): bir necha qalin, shaffof konturlar
        for lw, a in [(14, 0.04), (9, 0.07), (5, 0.12), (2.5, 0.25)]:
            ax.add_patch(PathPatch(path, fc="none", ec=neon, lw=lw, alpha=a,
                                   joinstyle="round", zorder=2))

        # gradient to'ldirish, bar shakliga kesilgan
        clip = PathPatch(path, fc="none", ec="none", transform=ax.transData)
        ax.add_patch(clip)
        im = ax.imshow(grad, cmap=cmap, aspect="auto", zorder=3,
                       extent=(0, xmax, i - h / 2, i + h / 2), interpolation="bicubic")
        im.set_clip_path(clip)

        # yuqori chetda ingichka yorug'lik chizig'i (neon trubka effekti)
        ax.plot([0, max(v - rx, 0)], [i + h / 2 - 0.06] * 2, color="white",
                alpha=0.18, lw=0.8, zorder=4, solid_capstyle="butt")

        # qiymat yozuvi
        val = ax.text(v + vmax * 0.015, i, fmt.format(v), va="center", ha="left",
                      fontsize=10, fontweight="bold", color=TEXT, zorder=5)
        val.set_path_effects([pe.withStroke(linewidth=4, foreground=neon, alpha=0.25),
                              pe.Normal()])

    # imshow limitlarni o'zgartirmasin
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.7, n - 0.3)
    return fig, ax


if __name__ == "__main__":
    # namuna ma'lumot — o'zingizning `t` (pandas Series) bilan almashtiring
    t = pd.Series({"Toshkent": 1240, "Samarqand": 860, "Buxoro": 640,
                   "Farg'ona": 720, "Andijon": 590, "Namangan": 510, "Xorazm": 380})
    for th in THEMES:
        fig, ax = cyber_barh(t, title="HUDUDLAR // SOTUVLAR",
                             subtitle="2026-yil, dona", theme=th)
        fig.savefig(f"cyber_barh_{th}.png", bbox_inches="tight", facecolor=BG)
        plt.close(fig)
