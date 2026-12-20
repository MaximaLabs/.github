<div align="center">
  <img src="assets/brand/browser-download-20261220T124850.238256102Z-3-Gemini_Generated_Image_cfb0f8981b652558.jpeg" alt="MaximaLabs — lab bukti keputusan otonom di Indonesia. Hasil bersih terukur, termasuk kegagalan. Satu metode menghubungkan proyek Agora, Olympus, Centurion, Prometheus, Pythia, dan Athena." width="100%">
</div>

<p align="center">
  <a href="https://maximalabs.tech"><img src="https://img.shields.io/badge/situs-maximalabs.tech-e8a33d?style=flat-square" alt="Situs: maximalabs.tech"></a>
  <a href="https://maximalabs.tech"><img src="https://img.shields.io/badge/lokasi-Indonesia-0a0a0b?style=flat-square" alt="Lokasi: Indonesia"></a>
  <a href="https://github.com/MaximaLabs"><img src="https://img.shields.io/badge/github-MaximaLabs-f4f4f5?style=flat-square" alt="GitHub: MaximaLabs"></a>
  <a href="https://www.npmjs.com/package/@maximalabs/dev-mcp-suite"><img src="https://img.shields.io/badge/npm-@maximalabs-7fb069?style=flat-square" alt="npm: @maximalabs"></a>
</p>

**Lab bukti keputusan otonom** — kami membandingkan manfaat dan biaya untuk keputusan ekonomi dan operasional. Hasil negatif juga diterbitkan; profit tidak diklaim sebelum gerbang buktinya lolos.

---

## Sedang berjalan

| Fokus | Status |
|---|---|
| Permukaan MCP pertama Centurion di dev-mcp-suite — pembungkus centurion-cli dan inventaris workspace | Dirilis 18–20 Des 2026 |
| Perawatan dev-mcp-suite — hardening keamanan checkpoint, init, UI, update-check | Aktif dirawat |
| Gerbang bukti Pythia — eksekusi tetap paper-first, promosi ke order live digerbang bukti forward | Paper-first · digerbang |
| Olympus dalam lockdown — detail publik tetap teaser | Lockdown · teaser-only |

---

## Proyek

| Proyek | Fungsi | Status |
|---|---|---|
| **Olympus** | Workspace Cloud Operation & L1 shifting | Aktif (privat) · lockdown |
| **Pythia** | Mesin keputusan ekonomi, paper/live gate | Aktif (privat) · laba belum terbukti |
| **Agora** | Keuangan & operasi multi-perusahaan | Aktif (privat) |
| **Centurion** | Armada node/agen (`hub.maximalabs.tech`) | Aktif (privat) |
| **Pantheon** | Hub tipis penghubung sesi agen existing | Aktif (privat) |
| [dev-mcp-suite](https://github.com/MaximaLabs/dev-mcp-suite) | Memori & handoff persisten untuk coding agent | Open source · 96★ · v3.6.2 di npm |
| [armada](https://github.com/MaximaLabs/armada) | Agent fabric antar-server, zero-dependency | Open source |
| [PROOF-KV](https://maximalabs.tech/projects/#proof-kv) | Audit log hash-chain (eksperimen Rattle) | Rencana |

Baris privat sengaja tidak ditautkan — repo privat mengembalikan 404 bagi pembaca di luar lab. Repo bertanda legacy/arsip pada deskripsinya bukan sumber kebenaran; ikuti penunjuk `CANONICAL.md` di repo tersebut.

---

## Prinsip bukti

1. **Hasil diukur bersih** — biaya, waktu pemeriksaan, dan pekerjaan ulang masuk hitungan.
2. **Hasil negatif diterbitkan** — termasuk saat kesimpulannya belum menguntungkan.
3. **Teaser berarti teaser** — sistem dalam lockdown tidak dibuka detailnya sampai pemilik membukanya.
4. **Gerbang sebelum klaim** — promosi ke uang atau beban nyata menunggu bukti forward, bukan backtest.

---

## Ekosistem ringkas

```
              ┌─────────────────────────────────┐
              │  satu metode pengukuran bersama │
              └─────────────────────────────────┘

  RISET EKONOMI             OPERASIONAL             PERKAKAS AGEN
  ─────────────             ───────────             ──────────────
  Pythia — paper/live gate  Olympus — shift desk    dev-mcp-suite — open source
  Prometheus — uji beban    Agora — keuangan        armada — open source
  Athena — riset            Centurion — fleet       Pantheon — hub sesi
```

Sistem privat tetap privat; yang terbuka bisa dibaca, diaudit, dan dijalankan siapa pun.

---

## Baru digabung

PR terbaru di repo publik, terbaru lebih dulu — tiap baris menautkan PR-nya.

| Tanggal | Repo | Perubahan |
|---|---|---|
| 2026-12-20 | dev-mcp-suite | [Perkakas centurion_workspaces](https://github.com/MaximaLabs/dev-mcp-suite/pull/24) |
| 2026-12-19 | dev-mcp-suite | [Pembungkus MCP centurion-cli](https://github.com/MaximaLabs/dev-mcp-suite/pull/23) |
| 2026-12-19 | armada | [Workflow hygiene bus armada](https://github.com/MaximaLabs/armada/pull/17) |
| 2026-12-18 | dev-mcp-suite | [Kontrak perkakas v3.5 yang hilang](https://github.com/MaximaLabs/dev-mcp-suite/pull/22) |

---

## Perangkat

**Bahasa:** Rust, Python, TypeScript/JavaScript, Go, SQL
**Infrastruktur:** Linux, Docker, Kubernetes, nginx, PostgreSQL, Alibaba Cloud, GCP, AWS
**Perkakas agen:** Node.js, MCP server, npm, GitHub Actions

---

## Kontak

Kirim laporan masalah, pertanyaan teknis, atau usulan kerja sama ke [hello@maximalabs.tech](mailto:hello@maximalabs.tech). Pembahasan kode lewat GitHub di repo yang bersangkutan.
