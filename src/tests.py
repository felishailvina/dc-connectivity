"""Uji kebenaran. NetworkX hanya dipakai sebagai pembanding hasil."""
import random
import networkx as nx

from graph import Graph, GraphError, connected_components
from kruskal import kruskal, DSU
from prim import prim
from dijkstra import dijkstra, INF


def random_graph(n, m, rng, ints=False):
    g = Graph()
    for i in range(n):
        g.add_vertex(i)
    for i in range(1, n):                       # pohon acak -> terhubung
        j = rng.randrange(i)
        g.add_edge(i, j, *(rng.randint(1, 20) if ints else rng.uniform(1, 20) for _ in range(2)))
    seen = {frozenset((e[0], e[1])) for e in g.edges}
    while g.m < m:
        a, b = rng.sample(range(n), 2)
        if frozenset((a, b)) in seen:
            continue
        seen.add(frozenset((a, b)))
        g.add_edge(a, b, *(rng.randint(1, 20) if ints else rng.uniform(1, 20) for _ in range(2)))
    return g


def to_nx(g, w):
    G = nx.Graph()
    G.add_nodes_from(g.vertices)
    for u, v, c, l in g.edges:
        G.add_edge(u, v, cost=c, lat=l)
    return G


def test_random_vs_networkx():
    rng = random.Random(7)
    for trial in range(200):
        n = rng.randint(2, 25)
        m = rng.randint(n - 1, min(n * (n - 1) // 2, 3 * n))
        g = random_graph(n, m, rng)
        G = to_nx(g, None)
        ref = nx.minimum_spanning_tree(G, weight="cost").size(weight="cost")
        assert abs(kruskal(g)[1] - ref) < 1e-6, "Kruskal != NetworkX"
        assert abs(prim(g, 0)[1] - ref) < 1e-6, "Prim != NetworkX"
        d, _ = dijkstra(g, 0)
        ref_d = nx.single_source_dijkstra_path_length(G, 0, weight="lat")
        for v in g.vertices:
            assert abs(d[v] - ref_d[v]) < 1e-6, "Dijkstra != NetworkX"
    print("OK  200 graf acak: Kruskal, Prim, Dijkstra sesuai NetworkX")


def test_tie_case_same_cost_different_edges():
    # Siklus 4 simpul dengan bobot sama: banyak MST valid; total biaya harus sama,
    # tetapi himpunan sisi yang dipilih Kruskal dan Prim (mulai C) dapat berbeda.
    g = Graph()
    for u, v in [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")]:
        g.add_edge(u, v, 1, 1)
    k, kc, _ = kruskal(g); p, pc, _ = prim(g, "C")
    assert kc == pc == 3
    ks = {frozenset(e[:2]) for e in k}; ps = {frozenset(e[:2]) for e in p}
    assert ks != ps
    print(f"OK  kasus bobot sama: total sama ({kc}); Kruskal={sorted(map(sorted, ks))} Prim(mulai C)={sorted(map(sorted, ps))}; identik={ks == ps}")


def test_disconnected():
    g = Graph()
    g.add_edge("A", "B", 1, 1); g.add_edge("C", "D", 2, 2)
    k, kc, ok = kruskal(g); p, pc, ok2 = prim(g)
    assert connected_components(g) == 2 and not ok and not ok2 and len(k) == 2 and kc == pc == 3
    d, _ = dijkstra(g, "A")
    assert d["C"] == INF and d["B"] == 1
    print("OK  graf tidak terhubung: forest 2 sisi, latensi tak terjangkau = inf")


def test_validation():
    g = Graph()
    for args in [("A", "A", 1, 1), ("A", "B", -1, 1), ("A", "B", 1, -5)]:
        try:
            g.add_edge(*args); raise AssertionError("seharusnya error")
        except GraphError:
            pass
    g.add_edge("A", "B", 1, 1)
    try:
        g.add_edge("B", "A", 2, 2); raise AssertionError("sisi ganda lolos")
    except GraphError:
        pass
    print("OK  validasi: self-loop, biaya/latensi negatif, sisi ganda ditolak")


def test_dsu():
    d = DSU(range(5))
    assert d.union(0, 1) and d.union(1, 2) and not d.union(0, 2) and d.find(0) == d.find(2) != d.find(3)
    print("OK  DSU")


if __name__ == "__main__":
    test_dsu(); test_validation(); test_disconnected(); test_tie_case_same_cost_different_edges()
    test_random_vs_networkx()
    print("SEMUA PENGUJIAN LULUS")
