# Metodologi dan pemetaan ke artikel

| Tahap | Perintah / berkas | Hasil | Bagian artikel |
|---|---|---|---|
| 1–2 Identifikasi & studi literatur | — | daftar 12 referensi terverifikasi (2021–2025) | 1, 2 |
| 3 Dataset | `src/generate_dataset.py` | `data/*.csv` | 3.2, Tabel 1 |
| 4 Pemodelan graf | `src/graph.py` | adjacency list + validasi | 3.3 |
| 5 Kruskal | `src/kruskal.py` | log TERIMA/TOLAK | 4.2, Tabel 2, Gambar 2 |
| 6 Prim | `src/prim.py` | log TAMBAH | 4.3, Tabel 3 |
| 7 Dijkstra | `src/dijkstra.py` | `output/pairs_latency.csv` | 4.4, Tabel 4–5, Gambar 3 |
| 8 Pengujian & perbandingan | `src/tests.py`, `src/main.py`, `src/analysis.py` | `test_log.txt`, `results.json`, `augment.csv` | 4.1, 4.5, 4.6, Tabel 6–7 |
| 9 Kompleksitas | `src/benchmark.py`, `src/analysis.py` | `benchmark.csv`, `fig_benchmark.png` | 4.7, Tabel 8, Gambar 4 |
| 10 Kesimpulan | — | — | 5 |

## Tiga jaringan yang dibandingkan Dijkstra
- **G**: semua 22 kandidat sisi (jaringan awal).
- **T_c**: MST berbobot biaya (hasil Kruskal = Prim).
- **T_l**: MST yang dibentuk Kruskal dengan bobot latensi — hanya pembanding, *bukan* jaminan latensi jalur minimum.

## Skenario augmentasi
`analysis.py` menambahkan setiap sisi non-MST (13 sisi) satu per satu ke T_c dan mencatat biaya total serta rata-rata/maks latensi. Ini evaluasi trade-off, bukan optimasi.

## Kompleksitas (sesuai kode)
| Algoritma | Waktu | Ruang | Dominan |
|---|---|---|---|
| Kruskal | O(E log V) | O(V+E) | `sorted()` atas sisi; DSU O(α(V)) amortisasi |
| Prim (lazy) | O(E log V) | O(V+E) | heap hingga O(E) entri |
| Dijkstra (lazy) | O((V+E) log V) per sumber | O(V+E) | all-pairs: O(V(V+E) log V) |
| Baca graf | O(E·Δ) | O(V+E) | cek sisi ganda pada daftar tetangga |
