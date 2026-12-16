"""Statistik tambahan, skenario MST + satu sisi, dan grafik benchmark.
Jalankan setelah main.py dan benchmark.py."""
import csv
import math
import statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

from graph import load_graph
from kruskal import kruskal
from dijkstra import all_pairs_latency


def hops_tree(g, edges):
    """Diameter (jumlah hop) pohon MST memakai BFS dua kali."""
    adj = {v: [] for v in g.vertices}
    for u, v, _, _ in edges:
        adj[u].append(v); adj[v].append(u)
    def bfs(s):
        d = {s: 0}; q = [s]
        for x in q:
            for y in adj[x]:
                if y not in d:
                    d[y] = d[x] + 1; q.append(y)
        far = max(d, key=d.get)
        return far, d[far]
    a, _ = bfs(g.vertices[0]); b, diam = bfs(a)
    deg = {v: len(adj[v]) for v in adj}
    return diam, deg


def main():
    out = []
    rows = list(csv.DictReader(open("output/pairs_latency.csv", encoding="utf-8")))
    r = [float(x["ratio_mst_cost_vs_original"]) for x in rows]
    lo = [float(x["latency_original_ms"]) for x in rows]
    lt = [float(x["latency_mst_cost_ms"]) for x in rows]
    out.append(f"Pasangan: {len(rows)}; rasio=1 (tidak berubah): {sum(1 for x in r if x <= 1.0005)}")
    out.append(f"Median latensi awal={statistics.median(lo):.2f} ms; median latensi MST={statistics.median(lt):.2f} ms")
    out.append(f"Median rasio={statistics.median(r):.3f}; pasangan rasio>=2: {sum(1 for x in r if x >= 2)}")
    out.append(f"Total latensi semua pasangan: awal={sum(lo):.2f} ms, MST={sum(lt):.2f} ms")
    worst = sorted(rows, key=lambda x: -float(x["ratio_mst_cost_vs_original"]))[:5]
    out.append("5 pasangan degradasi terbesar:")
    for x in worst:
        out.append(f"  {x['dc1']}-{x['dc2']}: {x['latency_original_ms']} -> {x['latency_mst_cost_ms']} ms (x{x['ratio_mst_cost_vs_original']})")
    g = load_graph("data/dataset.csv")
    k_edges = kruskal(g)[0]
    diam, deg = hops_tree(g, k_edges)
    out.append(f"Diameter MST (hop) = {diam}; derajat simpul MST = {deg}")
    out.append(f"Jumlah daun MST = {sum(1 for v in deg.values() if v == 1)}")

    # skenario augmentasi: MST + 1 sisi non-MST (evaluasi trade-off, bukan optimasi)
    tree_keys = {frozenset(e[:2]) for e in k_edges}
    base_cost = sum(e[2] for e in k_edges)
    base_mean = statistics.mean(v for (a, b), v in all_pairs_latency(g.subgraph_from_edges(k_edges)).items() if a < b)
    aug = []
    for e in g.edges:
        if frozenset(e[:2]) in tree_keys:
            continue
        h = g.subgraph_from_edges(k_edges + [e])
        lat = {p: v for p, v in all_pairs_latency(h).items() if p[0] < p[1]}
        mean, mx = statistics.mean(lat.values()), max(lat.values())
        aug.append((e[0], e[1], e[2], mean, mx, (base_mean - mean) / e[2]))
    aug.sort(key=lambda x: x[3])
    out.append(f"Augmentasi MST + 1 sisi (basis: biaya {base_cost:.2f}, rata2 {base_mean:.2f} ms). Urut rata2 latensi:")
    for u, v, c, mean, mx, eff in aug:
        out.append(f"  +{u}-{v} biaya+{c:.2f} total={base_cost + c:.2f} rata2={mean:.2f} ms maks={mx:.2f} ms "
                   f"penurunan/biaya={eff:.3f} ms per satuan")
    with open("output/augment.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["added_edge", "added_cost", "total_cost", "mean_latency_ms", "max_latency_ms", "mean_reduction_per_cost"])
        for u, v, c, mean, mx, eff in aug:
            w.writerow([f"{u}-{v}", c, round(base_cost + c, 2), round(mean, 2), round(mx, 2), round(eff, 3)])

    # benchmark: rasio waktu terhadap model teoretis
    b = list(csv.DictReader(open("output/benchmark.csv", encoding="utf-8")))
    out.append("Benchmark: waktu / (m log2 n) dalam nanodetik")
    for x in b:
        n, m = int(x["n"]), int(x["m"])
        f = m * math.log2(n)
        out.append(f"  {x['type']:<6} n={n:<5} m={m:<6} K={1e6*float(x['kruskal_ms'])/f:6.1f}  "
                   f"P={1e6*float(x['prim_ms'])/f:6.1f}  D={1e6*float(x['dijkstra_ms'])/f:6.1f}")
    open("output/analysis.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))

    fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.9))
    for ax, kind in zip(axes, ("sparse", "dense")):
        sel = [x for x in b if x["type"] == kind]
        ms = [int(x["m"]) for x in sel]
        for key, lab, mk in (("kruskal_ms", "Kruskal", "o"), ("prim_ms", "Prim", "s"), ("dijkstra_ms", "Dijkstra", "^")):
            ax.plot(ms, [float(x[key]) for x in sel], marker=mk, ms=2.5, lw=0.9, label=lab)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("jumlah sisi |E| (log)", fontsize=5.5); ax.set_ylabel("waktu (ms, log)", fontsize=5.5)
        ax.set_title(("Graf jarang |E|=4|V|" if kind == "sparse" else "Graf padat |E|≈|V|²/8"), fontsize=6)
        ax.tick_params(labelsize=5)
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.grid(alpha=.3, which="both", lw=.4)
        ax.legend(fontsize=5)
    fig.tight_layout(pad=0.3); fig.savefig("output/fig_benchmark.png", dpi=300); plt.close(fig)


if __name__ == "__main__":
    main()