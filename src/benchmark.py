"""Pengukuran waktu eksekusi nyata pada graf acak (seed tetap).
Jalankan dari root repo: python src/benchmark.py  -> output/benchmark.csv"""
import csv
import random
import statistics
import time
import platform

from kruskal import kruskal
from prim import prim
from dijkstra import dijkstra
from tests import random_graph


def timeit(fn, reps=15):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter(); fn(); ts.append(time.perf_counter() - t0)
    return statistics.median(ts) * 1000   # ms


def main():
    rng = random.Random(2026)
    rows = []
    # sparse (m = 4n) dan dense (m ~ n^2/8)
    configs = [("sparse", n, 4 * n) for n in (100, 200, 400, 800, 1600, 3200)]
    configs += [("dense", n, n * (n - 1) // 8) for n in (100, 200, 400, 800)]
    for kind, n, m in configs:
        g = random_graph(n, m, rng)
        rows.append([kind, n, g.m,
                     round(timeit(lambda: kruskal(g)), 3),
                     round(timeit(lambda: prim(g, 0)), 3),
                     round(timeit(lambda: dijkstra(g, 0)), 3)])
        print(rows[-1])
    with open("output/benchmark_env.txt", "w", encoding="utf-8") as f:
        f.write(f"Python {platform.python_version()} | {platform.processor() or platform.machine()} | "
                f"{platform.system()} {platform.release()} | median dari 15 pengulangan\n")
    with open("output/benchmark.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["type", "n", "m", "kruskal_ms", "prim_ms", "dijkstra_ms"])
        w.writerows(rows)


if __name__ == "__main__":
    main()