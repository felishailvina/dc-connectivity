"""Membangkitkan dataset simulasi (data/dataset.csv dan data/nodes.csv) dengan seed 42.

Biaya dan latensi bukan hasil pengukuran; lokasi kota hanya penempatan hipotetis.
  latensi_ms = jarak_km * rute * 0.005 + 2.0   (rute ~ U(1.3, 1.8))
  biaya      = (1 + 0.0012 * jarak_km) * medan (medan ~ U(0.8, 1.6))
Faktor rute dan medan diacak terpisah supaya biaya minimum tidak sama dengan latensi minimum.
"""
import csv
import math
import random

SEED = 42

# (id, kota hipotetis, lintang, bujur)
NODES = [
    ("DC-A", "Singapore",     1.35,  103.82),
    ("DC-B", "Tokyo",        35.68,  139.69),
    ("DC-C", "Sydney",      -33.87,  151.21),
    ("DC-D", "Mumbai",       19.08,   72.88),
    ("DC-E", "Frankfurt",    50.11,    8.68),
    ("DC-F", "London",       51.51,   -0.13),
    ("DC-G", "Virginia",     38.95,  -77.45),
    ("DC-H", "Oregon",       45.59, -121.18),
    ("DC-I", "Sao Paulo",   -23.55,  -46.63),
    ("DC-J", "Johannesburg",-26.20,   28.05),
]

# Kandidat koneksi (22 sisi): graf terhubung, tidak lengkap
EDGES = [
    ("DC-A","DC-B"),("DC-A","DC-C"),("DC-A","DC-D"),("DC-A","DC-E"),
    ("DC-B","DC-C"),("DC-B","DC-H"),("DC-B","DC-D"),
    ("DC-C","DC-H"),("DC-C","DC-J"),
    ("DC-D","DC-E"),("DC-D","DC-J"),("DC-D","DC-F"),
    ("DC-E","DC-F"),("DC-E","DC-G"),("DC-E","DC-J"),
    ("DC-F","DC-G"),("DC-F","DC-I"),
    ("DC-G","DC-H"),("DC-G","DC-I"),
    ("DC-H","DC-I"),("DC-I","DC-J"),("DC-B","DC-G"),
]

def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * r * math.asin(math.sqrt(a))

def main(path="data/dataset.csv"):
    rng = random.Random(SEED)
    pos = {n[0]: (n[2], n[3]) for n in NODES}
    rows = []
    for u, v in EDGES:
        d = haversine(*pos[u], *pos[v])
        route = rng.uniform(1.3, 1.8)
        terrain = rng.uniform(0.8, 1.6)
        latency = d * route * 0.005 + 2.0
        cost = (1.0 + 0.0012 * d) * terrain
        rows.append((u, v, round(d, 1), round(cost, 2), round(latency, 2)))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "target", "distance_km", "cost_musd_sim", "latency_ms_sim"])
        w.writerows(rows)
    with open("data/nodes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "hypothetical_region", "lat", "lon"])
        w.writerows(NODES)
    print(f"{len(rows)} edges written to {path}")

if __name__ == "__main__":
    main()