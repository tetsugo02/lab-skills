"""進捗報告と論文で共通の作図スタイル．

寸法・フォント・線・色をここで決め，図ごとに変えない．save() は，決まりから外れた要素を警告する．
"""
import re
import sys
from pathlib import Path

import matplotlib
import matplotlib.font_manager

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_hex
from matplotlib.patches import Circle, FancyBboxPatch

# 幅（inch）．2 段組の論文の 1 段と 2 段に合わせる
WIDTH = {"single": 3.5, "double": 7.16}
FONT = 9          # 文字は 9 pt の 1 種類．小さくする必要があれば図を分ける
LINE = 0.8        # 軸・枠・矢印
DATA_LINE = 1.5   # データの折れ線

# 色と意味の対応．全部の図，全部の報告で同じにする
INK = "#222222"      # 文字，軸，矢印
OURS = "#0072B2"     # 提案手法
SUCCESS = "#009E73"  # 成功
FAIL = "#D55E00"     # 失敗
BASE = "#8C8C8C"     # baseline，補助のデータ，注釈
LIGHT = "#EDEDED"    # 範囲の塗り
WHITE = "#FFFFFF"
_ALLOWED = {c.lower() for c in (INK, OURS, SUCCESS, FAIL, BASE, LIGHT, WHITE)}
_CHROMA = {c.lower() for c in (OURS, SUCCESS, FAIL)}
_lang = "en"


def setup(lang="en"):
    """最初に 1 回呼ぶ．図の文字は英語が既定．lang="ja" は日本語の図を頼まれたときだけ使う．"""
    global _lang
    _lang = lang
    fonts = ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"]
    if lang == "ja":
        fonts += ["Hiragino Sans", "Noto Sans CJK JP"]
    have = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
    fonts = [f for f in fonts if f in have]
    plt.rcParams.update({
        "font.family": fonts, "font.size": FONT, "mathtext.fontset": "stixsans",
        "axes.labelsize": FONT, "axes.titlesize": FONT, "xtick.labelsize": FONT,
        "ytick.labelsize": FONT, "legend.fontsize": FONT,
        "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
        "xtick.color": INK, "ytick.color": INK,
        "axes.linewidth": LINE, "xtick.major.width": LINE, "ytick.major.width": LINE,
        "xtick.major.size": 3, "ytick.major.size": 3, "lines.linewidth": DATA_LINE, "lines.markersize": 5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "legend.frameon": False, "legend.handletextpad": 0.4,
        "figure.facecolor": "white", "savefig.facecolor": "white",
        "pdf.fonttype": 42, "svg.fonttype": "none",
    })


def new_fig(width="single", height=2.2, **subplots_kw):
    """データの図．幅は 2 種類だけにして，並べたときの文字の大きさをそろえる．"""
    return plt.subplots(figsize=(WIDTH[width], height), layout="constrained", **subplots_kw)


def canvas(width="double", height=2.0):
    """箱と矢印の図．座標の単位は inch．"""
    fig = plt.figure(figsize=(WIDTH[width], height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH[width]), ax.set_ylim(0, height), ax.axis("off")
    return fig, ax


def box(ax, x, y, text, w=1.25, h=0.42, ours=False):
    """中心 (x, y) の箱．文字は 3 語まで．ours=True は提案手法の部分だけに使う．"""
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.05",
        facecolor=WHITE, edgecolor=OURS if ours else INK, linewidth=1.6 if ours else LINE))
    ax.text(x, y, text, ha="center", va="center")


def arrow(ax, *points):
    """points を順に結ぶ矢印．折れ線は直角に曲げる．流れを表すときだけ使う．"""
    xs, ys = zip(*points)
    if len(points) > 2:
        ax.plot(xs[:-1], ys[:-1], color=INK, lw=LINE, solid_capstyle="butt", solid_joinstyle="miter")
    ax.annotate("", xy=points[-1], xytext=points[-2],
                arrowprops=dict(arrowstyle="-|>,head_width=0.18,head_length=0.36", color=INK, lw=LINE,
                                shrinkA=0, shrinkB=0))


def note(ax, text, xy, xytext, **kw):
    """図の一点を説明する注釈．流れの矢印と混同しないように，灰色の細い線（矢じりなし）で結ぶ．"""
    ax.annotate(text, xy=xy, xytext=xytext, color=INK,
                arrowprops=dict(arrowstyle="-", color=BASE, lw=LINE, shrinkA=1, shrinkB=2), **kw)


def badge(ax, x, y, n):
    """進捗の番号の印．"""
    ax.add_patch(Circle((x, y), 0.095, facecolor=INK, edgecolor=INK, lw=0))
    ax.text(x, y - 0.005, str(n), color=WHITE, ha="center", va="center_baseline", fontweight="bold")


def panel(ax, letter, x=0.0, y=1.02):
    """(a)，(b) の印．"""
    ax.text(x, y, f"({letter})", transform=ax.transAxes, fontweight="bold", ha="left", va="bottom")


def _lint(fig):
    out, chroma, words = [], set(), 0
    texts = [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]
    ticks = {id(t) for ax in fig.axes for t in ax.get_xticklabels() + ax.get_yticklabels()}
    for t in texts:
        s = t.get_text()
        if abs(t.get_fontsize() - FONT) > 0.1:
            out.append(f"文字の大きさが {t.get_fontsize():g} pt: {s!r}")
        if _lang == "en" and re.search(r"[^\x00-\x7F–−×≥≤±°µ]", s):
            out.append(f"英語でない文字: {s!r}")
        if id(t) not in ticks:
            n = len(re.findall(r"[A-Za-z]+", s))
            words += n
            if n > 4:
                out.append(f"ラベルが長い（4 語まで）: {s!r}")
    if words > 30:
        out.append(f"図の中の語が多い（{words} 語）．説明は caption に移す")

    def color(c, what):
        if c is None or (isinstance(c, str) and c == "none"):
            return
        h = to_hex(c).lower()
        if h not in _ALLOWED:
            out.append(f"決めた色でない: {h}（{what}）")
        chroma.update({h} & _CHROMA)

    for ax in fig.axes:
        for p in ax.patches:
            if p.get_facecolor()[3]:
                color(p.get_facecolor(), "塗り")
            if p.get_linewidth() and p.get_edgecolor()[3]:
                color(p.get_edgecolor(), "枠")
        for l in ax.lines:
            color(l.get_color(), "線")
        for c in ax.collections:
            for f in c.get_facecolor():
                color(f, "点")
    if len(chroma) > 2:
        out.append("有彩色が 3 色ある．2 色までに減らす")
    return out


def save(fig, path):
    """PNG（報告用，300 dpi）と PDF（論文用）を同じ名前で書き出す．"""
    path = Path(path)
    for m in dict.fromkeys(_lint(fig)):
        print(f"[style] {path.stem}: {m}", file=sys.stderr)
    fig.savefig(path.with_suffix(".png"), dpi=300)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)
