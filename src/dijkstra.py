"""Dijkstra (binary heap), bobot = latensi (harus >= 0)."""
import heapq

INF = float("inf")


def dijkstra(g, source):
    """Kembalikan (dist, prev): latensi minimum dari source ke semua simpul.
    Simpul tak terjangkau memiliki dist = inf."""
    if source not in g.adj:
        raise ValueError(f"Simpul sumber tidak ada: {source}")
    dist = {v: INF for v in g.vertices}
    prev = {v: None for v in g.vertices}
    dist[source] = 0.0
    heap = [(0.0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                            # entri usang
        for v, _, lat in g.adj[u]:
            nd = d + lat
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def path_to(prev, source, target):
    """Rekonstruksi jalur source -> target; None bila tidak terjangkau."""
    path, cur = [], target
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path if path and path[0] == source else None


def all_pairs_latency(g):
    """Jalankan Dijkstra dari setiap simpul. Kembalikan dict[(u,v)] = latensi minimum."""
    res = {}
    for s in g.vertices:
        dist, _ = dijkstra(g, s)
        for t in g.vertices:
            if s != t:
                res[(s, t)] = dist[t]
    return res