"""Struktur graf berbobot tak berarah (adjacency list) + pembaca CSV."""
import csv


class GraphError(ValueError):
    """Kesalahan validasi input graf."""


class Graph:
    """Graf tak berarah; setiap sisi punya dua bobot: cost (biaya) dan latency (latensi)."""

    def __init__(self):
        self.vertices = []          # urutan stabil simpul
        self.adj = {}               # adjacency list: u -> list[(v, cost, latency)]
        self.edges = []             # daftar sisi unik: (u, v, cost, latency)

    def add_vertex(self, v):
        if v not in self.adj:
            self.adj[v] = []
            self.vertices.append(v)

    def add_edge(self, u, v, cost, latency):
        # validasi input
        if u == v:
            raise GraphError(f"Self-loop tidak diizinkan: {u}")
        if cost < 0:
            raise GraphError(f"Biaya negatif pada sisi {u}-{v}: {cost}")
        if latency < 0:
            raise GraphError(f"Latensi negatif pada sisi {u}-{v}: {latency} "
                             "(Dijkstra mensyaratkan bobot tidak negatif)")
        if any(w == v for w, _, _ in self.adj.get(u, [])):
            raise GraphError(f"Sisi ganda: {u}-{v}")
        self.add_vertex(u)
        self.add_vertex(v)
        # asumsi: koneksi dua arah dan bobot simetris
        self.adj[u].append((v, cost, latency))
        self.adj[v].append((u, cost, latency))
        self.edges.append((u, v, cost, latency))

    def subgraph_from_edges(self, edge_list):
        """Bangun graf baru dari daftar sisi (u, v, cost, latency), simpul tetap sama."""
        g = Graph()
        for v in self.vertices:
            g.add_vertex(v)
        for u, v, c, l in edge_list:
            g.add_edge(u, v, c, l)
        return g

    @property
    def n(self):
        return len(self.vertices)

    @property
    def m(self):
        return len(self.edges)


def load_graph(path):
    """Baca dataset CSV (source,target,distance_km,cost_musd_sim,latency_ms_sim)."""
    g = Graph()
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            needed = {"source", "target", "cost_musd_sim", "latency_ms_sim"}
            if reader.fieldnames is None or not needed <= set(reader.fieldnames):
                raise GraphError(f"Kolom wajib: {sorted(needed)}")
            for i, row in enumerate(reader, start=2):
                try:
                    cost = float(row["cost_musd_sim"])
                    lat = float(row["latency_ms_sim"])
                except ValueError:
                    raise GraphError(f"Baris {i}: bobot bukan angka")
                g.add_edge(row["source"].strip(), row["target"].strip(), cost, lat)
    except FileNotFoundError:
        raise GraphError(f"File tidak ditemukan: {path}")
    if g.n == 0:
        raise GraphError("Dataset kosong")
    return g


def connected_components(g):
    """Jumlah komponen terhubung (DFS iteratif)."""
    seen, comps = set(), 0
    for s in g.vertices:
        if s in seen:
            continue
        comps += 1
        stack = [s]
        seen.add(s)
        while stack:
            u = stack.pop()
            for v, _, _ in g.adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return comps