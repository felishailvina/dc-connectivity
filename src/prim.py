"""Algoritma Prim dengan priority queue (binary heap, heapq), bobot = biaya."""
import heapq


def prim(g, start=None, log=None):
    """Kembalikan (mst_edges, total_cost, is_spanning_tree).

    Graf tidak terhubung: Prim hanya menjangkau komponen yang memuat `start`,
    sehingga is_spanning_tree False. Untuk membandingkan dengan Kruskal (forest),
    Prim dijalankan ulang dari simpul yang belum dikunjungi (minimum spanning forest).
    """
    if start is not None and start not in g.adj:
        raise ValueError(f"Simpul awal tidak ada: {start}")
    visited, mst, total = set(), [], 0.0
    roots = ([start] if start else []) + [v for v in g.vertices if v != start]
    for root in roots:
        if root in visited:
            continue
        visited.add(root)
        heap = [(c, root, v, l) for v, c, l in g.adj[root]]
        heapq.heapify(heap)
        while heap:
            c, u, v, l = heapq.heappop(heap)    # sisi termurah yang keluar dari pohon
            if v in visited:
                continue                        # lazy deletion
            visited.add(v)
            mst.append((u, v, c, l))
            total += c
            if log is not None:
                log.append(f"TAMBAH {u}-{v} biaya={c:.2f}")
            for w, c2, l2 in g.adj[v]:
                if w not in visited:
                    heapq.heappush(heap, (c2, v, w, l2))
    return mst, round(total, 6), len(mst) == g.n - 1
