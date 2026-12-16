# Data Center Connectivity: Perbandingan Algoritma Kruskal, Prim, dan Dijkstra

Pemodelan 10 data center sebagai graf berbobot tak berarah dengan 22 kandidat koneksi. Setiap sisi punya dua bobot: biaya pembangunan dan latensi. Kruskal dan Prim dipakai untuk mencari jaringan termurah (MST berdasarkan biaya), lalu Dijkstra dipakai untuk melihat seberapa besar latensi antar data center berubah setelah jaringan dipangkas menjadi MST.

## Hasil (Output)

| Jaringan | Sisi | Biaya | Latensi rata-rata | Latensi maks |
|---|---|---|---|---|
| Semua kandidat | 22 | 245.38 | 87.35 ms | 159.40 ms |
| MST (Kruskal = Prim) | 9 | 66.56 | 123.77 ms | 257.91 ms |
| MST + sisi DC-G–DC-I | 10 | 79.75 | 112.00 ms | 214.96 ms |

Kruskal dan Prim menghasilkan MST yang sama. Biayanya turun 72.9%, tapi 30 dari 45 pasangan data center jadi lebih lambat. Kasus terparah DC-B–DC-H: 57.59 ms menjadi 212.67 ms, karena tautan langsungnya dibuang dan jalurnya harus memutar lewat lima hop.

![MST](output/fig_mst.png)
![Jalur DC-B ke DC-H](output/fig_jalur.png)

## Kompleksitas

| Algoritma | Waktu | Ruang |
|---|---|---|
| Kruskal | O(E log V) | O(V + E) |
| Prim | O(E log V) | O(V + E) |
| Dijkstra | O((V + E) log V) | O(V + E) |

Detail tahapan penelitian dan pemetaannya ke bagian artikel ada di `docs/METODOLOGI.md`.

## Dokumen Final

| Dokumen | Lokasi |
|---|---|
| Artikel (Word) | `article/Cost-Minimal_Inter-Data-Center_Connectivity_for_AI_Infrastructure__A_Comparative_Analysis_of_Kruskal_Prim_and_Dijkstra_Algorithms.docx` |
| Artikel (PDF) | `article/Cost-Minimal_Inter-Data-Center_Connectivity_for_AI_Infrastructure__A_Comparative_Analysis_of_Kruskal_Prim_and_Dijkstra_Algorithms.pdf` |
| Slide presentasi (PDF) | `presentation/Konektivitas_Antar-Data_Center_Untuk_Infrastruktur_AI.pdf` |
| Link jurnal tujuan | `LINK_JURNAL.txt` ([ITSmart](https://jurnal.uns.ac.id/itsmart)) |
| Link presentasi (Youtube) | https://youtu.be/GUxy_Enwtmk |
