"""Menjalankan Kruskal, Prim, Dijkstra pada dataset yang sama dan membandingkan hasilnya.

Pemakaian (dari folder root repositori):
    python src/main.py                 # memakai data/dataset.csv
    python src/main.py path/lain.csv   # dataset lain
"""
import csv
import json
import statistics
import sys

from graph import load_graph, connected_components, GraphError
from kruskal import kruskal
from prim import prim
from dijkstra import dijkstra, path_to, all_pairs_latency, INF


def fmt_edges(edges):
    return ", ".join(f"{u}-{v}" for u, v, _, _ in sorted(edges, key=lambda e: (e[2], e[0], e[1])))


def edge_key(e):
    return frozenset((e[0], e[1]))


def run(path="data/dataset.csv", out_dir="output"):
    g = load_graph(path)
    print(f"Dataset: {path}  |V|={g.n}  |E|={g.m}  komponen={connected_components(g)}")
    print("Catatan: biaya dan latensi adalah data simulasi.\n")
    total_cost_all = sum(e[2] for e in g.edges)

    # Kruskal
    klog = []
    k_edges, k_cost, k_ok = kruskal(g, klog)
    print("=== KRUSKAL (bobot = biaya) ===")
    print("\n".join("  " + s for s in klog))
    print(f"  Sisi MST      : {fmt_edges(k_edges)}")
    print(f"  Total biaya   : {k_cost:.2f} (spanning tree lengkap: {k_ok})\n")

    # Prim
    plog = []
    p_edges, p_cost, p_ok = prim(g, g.vertices[0], plog)
    print(f"=== PRIM (bobot = biaya, mulai {g.vertices[0]}) ===")
    print("\n".join("  " + s for s in plog))
    print(f"  Sisi MST      : {fmt_edges(p_edges)}")
    print(f"  Total biaya   : {p_cost:.2f} (spanning tree lengkap: {p_ok})\n")

    same_set = {edge_key(e) for e in k_edges} == {edge_key(e) for e in p_edges}
    print("=== PERBANDINGAN KRUSKAL vs PRIM ===")
    print(f"  Total biaya sama      : {abs(k_cost - p_cost) < 1e-9}")
    print(f"  Himpunan sisi identik : {same_set}")
    print(f"  Total biaya seluruh kandidat sisi: {total_cost_all:.2f}; "
          f"penghematan MST: {100*(1-k_cost/total_cost_all):.1f}%\n")

    # Dijkstra
    tree = g.subgraph_from_edges(k_edges)                       # jaringan hasil MST (biaya)
    lat_edges = kruskal(g.subgraph_from_edges([(u, v, l, l) for u, v, c, l in g.edges]))[0]
    # pembanding: MST dengan bobot latensi
    base_edges = [(u, v, c, l) for (u, v, _, _) in lat_edges
                  for (a, b, c, l) in g.edges if {a, b} == {u, v}]
    lat_tree = g.subgraph_from_edges(base_edges)
    lat_tree_cost = sum(e[2] for e in base_edges)

    lg = all_pairs_latency(g)
    lt = all_pairs_latency(tree)
    ll = all_pairs_latency(lat_tree)
    pairs = sorted(lg)
    pairs = [(a, b) for (a, b) in pairs if a < b]

    def stats(d):
        vals = [d[p] for p in pairs]
        return statistics.mean(vals), max(vals)

    mg, xg = stats(lg)
    mt, xt = stats(lt)
    ml, xl = stats(ll)
    ratios = [lt[p] / lg[p] for p in pairs]
    worse = sum(1 for p in pairs if lt[p] > lg[p] + 1e-9)
    print("=== DIJKSTRA (bobot = latensi) ===")
    print(f"  Jumlah pasangan DC dievaluasi: {len(pairs)}")
    print(f"  {'Jaringan':<28}{'Sisi':>5}{'Biaya':>9}{'Rata2 (ms)':>12}{'Maks (ms)':>11}")
    print(f"  {'Awal (semua kandidat sisi)':<28}{g.m:>5}{total_cost_all:>9.2f}{mg:>12.2f}{xg:>11.2f}")
    print(f"  {'MST biaya (Kruskal/Prim)':<28}{tree.m:>5}{k_cost:>9.2f}{mt:>12.2f}{xt:>11.2f}")
    print(f"  {'MST latensi (baseline)':<28}{lat_tree.m:>5}{lat_tree_cost:>9.2f}{ml:>12.2f}{xl:>11.2f}")
    print(f"  Pasangan DC yang latensinya memburuk di MST biaya: {worse}/{len(pairs)}")
    print(f"  Rasio latensi MST/awal  rata2={statistics.mean(ratios):.3f}  maks={max(ratios):.3f}  min={min(ratios):.3f}\n")

    # contoh jalur untuk sumber pertama ke tujuan terakhir
    s, t = max(pairs, key=lambda q: lt[q] / lg[q])          # pasangan dengan degradasi terbesar
    print(f"  Pasangan dengan degradasi latensi terbesar: {s} <-> {t}")
    for name, gr in (("Awal", g), ("MST biaya", tree)):
        dist, prev = dijkstra(gr, s)
        p = path_to(prev, s, t)
        print(f"  Jalur {s}->{t} [{name}]: {' -> '.join(p)}  latensi={dist[t]:.2f} ms")
    print()

    # simpan hasil
    with open(f"{out_dir}/pairs_latency.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dc1", "dc2", "latency_original_ms", "latency_mst_cost_ms",
                    "latency_mst_latency_ms", "ratio_mst_cost_vs_original"])
        for p in pairs:
            w.writerow([p[0], p[1], round(lg[p], 2), round(lt[p], 2), round(ll[p], 2),
                        round(lt[p] / lg[p], 3)])
    result = {
        "worst_pair": [s, t],
        "n": g.n, "m": g.m,
        "kruskal": {"cost": k_cost, "edges": [[u, v] for u, v, _, _ in k_edges]},
        "prim": {"cost": p_cost, "edges": [[u, v] for u, v, _, _ in p_edges]},
        "same_edge_set": same_set, "total_cost_all_edges": round(total_cost_all, 2),
        "latency": {
            "original": {"mean": mg, "max": xg},
            "mst_cost": {"mean": mt, "max": xt},
            "mst_latency": {"mean": ml, "max": xl, "cost": round(lat_tree_cost, 2),
                            "edges": [[u, v] for u, v, _, _ in base_edges]},
            "pairs_worse": worse, "pairs": len(pairs),
            "ratio_mean": statistics.mean(ratios), "ratio_max": max(ratios),
        },
    }
    with open(f"{out_dir}/results.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    return g, k_edges, tree, result


if __name__ == "__main__":
    try:
        run(sys.argv[1] if len(sys.argv) > 1 else "data/dataset.csv")
    except GraphError as e:
        print(f"[ERROR INPUT] {e}")
        sys.exit(1)
