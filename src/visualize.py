"""Membuat gambar graf awal, MST, dan jalur terpendek (matplotlib)."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from main import run
from dijkstra import dijkstra, path_to


def load_pos(path="data/nodes.csv"):
    with open(path, encoding="utf-8") as f:
        pos = {r["id"]: (float(r["lon"]), float(r["lat"])) for r in csv.DictReader(f)}
    # Hanya untuk tampilan: geser DC-E dan DC-F agar tidak saling menimpa (jaraknya <700 km)
    pos["DC-F"] = (-18.0, 56.0)
    pos["DC-E"] = (14.0, 46.0)
    return pos


# Tampilan saja: sisi panjang yang hampir segaris dengan sisi lain digambar melengkung
# (kurva Bezier kuadratik); nilai = kelengkungan relatif. Posisi label t sepanjang sisi lurus.
CURVE = {frozenset(("DC-A", "DC-E")): 0.22, frozenset(("DC-D", "DC-F")): -0.22}
LABEL_T = {frozenset(("DC-B", "DC-H")): 0.25, frozenset(("DC-B", "DC-G")): 0.62,
           frozenset(("DC-C", "DC-H")): 0.25, frozenset(("DC-E", "DC-J")): 0.62}


def edge_xy(p1, p2, rad):
    """Titik-titik kurva Bezier kuadratik p1->p2 dengan titik kendali tegak lurus titik tengah."""
    (x1, y1), (x2, y2) = p1, p2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    cx, cy = mx - rad * (y2 - y1), my + rad * (x2 - x1)
    ts = [i / 30 for i in range(31)]
    xs = [(1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2 for t in ts]
    ys = [(1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2 for t in ts]
    return xs, ys


def draw(ax, g, pos, edges_hl=(), path_edges=(), title="", label="cost"):
    hl = {frozenset(e[:2]) for e in edges_hl}
    pe = {frozenset(e) for e in path_edges}
    for u, v, c, l in g.edges:
        k = frozenset((u, v))
        (x1, y1), (x2, y2) = pos[u], pos[v]
        if k in pe:
            col, lw, z = "#d62728", 2.0, 3
        elif k in hl:
            col, lw, z = "#1f77b4", 1.8, 2
        else:
            col, lw, z = "#bbbbbb", 0.6, 1
        rad = CURVE.get(k, 0.0)
        xs, ys = edge_xy(pos[u], pos[v], rad) if rad else ([x1, x2], [y1, y2])
        ax.plot(xs, ys, color=col, lw=lw, zorder=z)
        if k in hl or k in pe or not hl and not pe:
            val = c if label == "cost" else l
            if rad:
                lx, ly = xs[15], ys[15]
            else:
                t = LABEL_T.get(k, 0.5) if not hl and not pe else 0.5
                lx, ly = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
            ax.text(lx, ly, f"{val:g}", fontsize=5, ha="center",
                    va="center", zorder=5, bbox=dict(fc="white", ec="none", pad=0.4, alpha=.8))
    for v, (x, y) in pos.items():
        ax.scatter(x, y, s=120, c="#ffe08a", ec="k", lw=0.6, zorder=4)
        ax.text(x, y, v.replace("DC-", ""), ha="center", va="center", fontsize=6.5, zorder=6, weight="bold")
    ax.set_title(title, fontsize=7)
    ax.set_xticks([]); ax.set_yticks([])


def main():
    g, k_edges, tree, res = run(out_dir="output")
    pos = load_pos()
    fig, ax = plt.subplots(figsize=(3.4, 2.1))
    draw(ax, g, pos, title="Graf awal: 10 DC, 22 kandidat sisi (label = biaya simulasi)")
    fig.tight_layout(pad=0.3); fig.savefig("output/fig_graf_awal.png", dpi=300); plt.close(fig)

    fig, ax = plt.subplots(figsize=(3.4, 2.1))
    draw(ax, g, pos, edges_hl=k_edges,
         title=f"MST biaya (Kruskal = Prim): 9 sisi, total biaya {res['kruskal']['cost']:.2f}")
    fig.tight_layout(pad=0.3); fig.savefig("output/fig_mst.png", dpi=300); plt.close(fig)

    s, t = res["worst_pair"]
    fig, axes = plt.subplots(2, 1, figsize=(3.4, 4.0))
    for ax, (name, gr) in zip(axes, (("Jaringan awal", g), ("Jaringan MST", tree))):
        dist, prev = dijkstra(gr, s)
        p = path_to(prev, s, t)
        pe = list(zip(p, p[1:]))
        draw(ax, g if gr is g else gr, pos, edges_hl=(), path_edges=pe, label="lat",
             title=f"{name}: {s}->{t} = {dist[t]:.1f} ms")
    fig.tight_layout(pad=0.3); fig.savefig("output/fig_jalur.png", dpi=300); plt.close(fig)
    print("gambar tersimpan di output/")


if __name__ == "__main__":
    main()
