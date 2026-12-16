# Dataset simulasi

Semua nilai biaya dan latensi adalah data simulasi, bukan hasil pengukuran dari Google atau perusahaan lain. Lokasi kota hanya penempatan hipotetis untuk memperoleh jarak realistis.

| Berkas | Isi |
|---|---|
| `data/nodes.csv` | `id, hypothetical_region, lat, lon` untuk DC-A … DC-J |
| `data/dataset.csv` | `source, target, distance_km, cost_musd_sim, latency_ms_sim` untuk 22 kandidat sisi |

## Model pembangkitan (`src/generate_dataset.py`, seed 42)
- `distance_km` = jarak great-circle (Haversine, R = 6371 km).
- `latency_ms_sim` = `distance_km × r × 0.005 + 2.0`, `r ~ U(1.3, 1.8)`.
  0.005 ms/km ≈ propagasi cahaya di serat optik; `r` = rute kabel lebih panjang dari garis lurus (Bhattacherjee dkk. 2022, cISP); 2.0 ms = asumsi overhead perangkat per tautan.
- `cost_musd_sim` = `(1 + 0.0012 × distance_km) × τ`, `τ ~ U(0.8, 1.6)` (faktor medan darat/laut). Satuan “juta USD simulasi” hanyalah satuan relatif.
- Faktor `r` dan `τ` independen, sehingga sisi termurah tidak selalu berlatensi terendah.

## Pemilihan sisi
22 dari 45 pasangan (kepadatan 48.9%) dipilih manual: graf terhubung, tidak lengkap, memuat rute alternatif antarbenua (mis. DC-B–DC-H lintas Pasifik, DC-B–DC-G) sehingga perbedaan MST vs jaringan awal terlihat. Semua 22 bobot biaya berbeda, sehingga MST unik.

## Asumsi graf
Tak berarah; koneksi dua arah (full-duplex) dengan bobot simetris.
