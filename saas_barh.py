import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

# --- SaaS uslubidagi ranglar ---
SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#ececec"
BAR = "#257de0"        # asosiy (eng katta qiymat)
BAR_SOFT = "#9dc8f7"   # qolganlari


def _bar_path(w, y0, h, rx, ry):
    """Faqat o'ng burchaklari yumaloq to'rtburchak (data koordinatalarida)."""
    rx, ry = min(rx, w / 2), min(ry, h / 2)
    k = 0.5523                                # aylana uchun Bezier koeffitsienti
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


def saas_barh(t, title="Sarlavha", subtitle="", fmt="{:,.0f}", highlight_top=True):
    t = t.sort_values()                       # eng kattasi tepada
    n = len(t)
    fig, ax = plt.subplots(figsize=(9, 0.55 * n + 1.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)

    vmax = t.max()
    h = 0.62                                  # ingichka bar
    ax.set_yticks(range(n), t.index)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlim(0, vmax * 1.12)

    # minimal o'qlar va panjara
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=10.5, labelcolor=TEXT, pad=8)
    ax.tick_params(axis="x", length=0, labelsize=9, labelcolor=TEXT_2)
    ax.xaxis.set_major_formatter(lambda x, _: fmt.format(x))
    ax.grid(axis="x", color=GRID, linewidth=1, zorder=0)
    ax.set_axisbelow(True)

    # sarlavha va izoh (chapga tekislangan, SaaS dashboard uslubi)
    fig.text(0.02, 0.97, title, fontsize=15, fontweight="bold", color=TEXT,
             ha="left", va="top")
    if subtitle:
        fig.text(0.02, 0.97 - 0.42 / fig.get_figheight(), subtitle,
                 fontsize=10, color=TEXT_2, ha="left", va="top")

    fig.tight_layout(rect=(0, 0, 1, 1 - 0.75 / fig.get_figheight()))

    # piksel -> data nisbati (burchaklar aniq doira bo'lishi uchun)
    bbox = ax.get_window_extent()
    x_per_px = (vmax * 1.12) / bbox.width
    y_per_px = (n - 0.3 + 0.7) / bbox.height
    rad_px = 4 * fig.dpi / 72                 # ~4pt yumaloq uch
    rx, ry = rad_px * x_per_px, rad_px * y_per_px

    for i, (label, v) in enumerate(t.items()):
        is_top = v == vmax
        color = BAR if (is_top or not highlight_top) else BAR_SOFT
        # bitta yaxlit shakl: chap tomoni to'g'ri, o'ng uchi yumaloq
        ax.add_patch(PathPatch(_bar_path(v, i - h / 2, h, rx, ry),
                               fc=color, ec="none", lw=0, zorder=3))
        # qiymat bar oxirida
        ax.text(v + vmax * 0.012, i, fmt.format(v), va="center", ha="left",
                fontsize=10, color=TEXT, fontweight="bold", zorder=4)
    return fig, ax


if __name__ == "__main__":
    # namuna ma'lumot — o'zingizning `t` (pandas Series) bilan almashtiring
    t = pd.Series({"Toshkent": 1240, "Samarqand": 860, "Buxoro": 640,
                   "Farg'ona": 720, "Andijon": 590, "Namangan": 510, "Xorazm": 380})
    fig, ax = saas_barh(t, title="Hududlar bo'yicha sotuvlar",
                        subtitle="2026-yil, dona")
    fig.savefig("saas_barh.png", bbox_inches="tight", facecolor=SURFACE)
    plt.show()
