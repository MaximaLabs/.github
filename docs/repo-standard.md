# Standar repo publik MaximaLabs

[Profil organisasi](../profile/README.md) menampilkan proyek yang bisa dibaca pengunjung tanpa login. Lihat [AGENTS.md](../AGENTS.md) untuk standar README, branch, commit, dan CI.

## Rujukan proyek

| Proyek | Ruang lingkup | Status |
| --- | --- | --- |
| [Armada](https://github.com/MaximaLabs/armada) | Bus, daemon, dan CLI untuk koordinasi agen lintas server | Aktif |
| [Dev MCP Suite](https://github.com/MaximaLabs/dev-mcp-suite) | Server MCP lokal, termasuk integrasi opsional dengan Armada | Aktif, repo kanonis Dev MCP Suite |
| [ack-gcp-guard](https://github.com/MaximaLabs/ack-gcp-guard) | Pemeriksaan konfigurasi dan biaya cloud | Arsip |

## Saat proyek berpindah

- Konfirmasikan repo kanonis dengan pengelola dan periksa bahwa tujuan bisa dibuka tanpa login.
- Cantumkan status legacy dan tautan tujuan di awal README repo lama. Gunakan `CANONICAL.md` untuk menjelaskan cakupan migrasi dan bagian yang masih berlaku.
- Jika pengganti publik belum terkonfirmasi, cukup tampilkan status arsip. Nama serupa dan isi yang identik belum membuktikan hubungan penerus.
- Sebelum merujuk branch lama, bandingkan commit terhadap branch default dan periksa PR yang masih terbuka. Branch rilis atau keluaran otomatis bisa tetap diperlukan.

## Saat memperbarui profil

Periksa deskripsi, status, topics, dan homepage proyek. Cocokkan lisensi dengan teks yang disetujui pemilik dan tautkan hasil CI yang sesuai dengan branch default. Tinjau pratinjau Markdown beserta semua tautan publik sebelum mengajukan PR.
