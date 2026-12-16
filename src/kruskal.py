"""Algoritma Kruskal + Disjoint Set Union (Union-Find), bobot = biaya."""


class DSU:
    """Disjoint Set Union dengan path compression (iteratif) dan union by rank."""

    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:          # path compression
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                       # sudah satu komponen -> akan membentuk siklus
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                   # union by rank
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal(g, log=None):
    """Kembalikan (mst_edges, total_cost, is_spanning_tree).

    Jika graf tidak terhubung hasilnya minimum spanning forest (n - k sisi);
    is_spanning_tree bernilai False.
    log: list opsional untuk mencatat keputusan tiap sisi.
    """
    # urut naik berdasarkan biaya; tie-break deterministik (u, v)
    ordered = sorted(g.edges, key=lambda e: (e[2], e[0], e[1]))
    dsu = DSU(g.vertices)
    mst, total = [], 0.0
    for u, v, c, l in ordered:
        if dsu.union(u, v):
            mst.append((u, v, c, l))
            total += c
            if log is not None:
                log.append(f"TERIMA {u}-{v} biaya={c:.2f}")
            if len(mst) == g.n - 1:
                break                           # early stop: pohon sudah lengkap
        elif log is not None:
            log.append(f"TOLAK  {u}-{v} biaya={c:.2f} (membentuk siklus)")
    return mst, round(total, 6), len(mst) == g.n - 1
