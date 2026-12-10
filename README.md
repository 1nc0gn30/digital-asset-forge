<div align="center">
  <img src="assets/hero-banner.svg" alt="Digital Asset Forge Banner" width="100%" />
  <h1>Digital Asset Forge</h1>
  <p>300 DPI multi-ratio wall art pack generator with Etsy ZIP packing, printing guides, and local MCP tools.</p>
  <p>
    <img src="https://img.shields.io/badge/version-2.7.0-blue?style=flat-square" alt="version 2.7.0" />
    <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="license MIT" />
    <img src="https://img.shields.io/badge/python-%3E%3D3.10-3776AB?style=flat-square" alt="python 3.10 or later" />
    <img src="https://img.shields.io/badge/deps-zero-lightgrey?style=flat-square" alt="zero external dependencies" />
  </p>
</div>

| 5 ratio families (300 DPI) | 6 MCP tools | `http://127.0.0.1:8118` | 0 external deps (stdlib) |
| :---: | :---: | :---: | :---: |
| `2:3`, `3:4`, `4:5`, `11:14`, `ISO` | `forge_*` via stdio JSON-RPC 2.0 | Loopback daemon + static UI | Python 3.10+, plain JS |

## 30-Second Quickstart

```bash
# 1. Start the local daemon (verified default in server.py and package.json)
python3 server.py --host 127.0.0.1 --port 8118

# 2. Open the workstation UI
# http://127.0.0.1:8118

# 3. Generate a pack manifest from the CLI
digital-asset-forge manifest --title "Celestial Obsidian Horizon" --artist "1nc0gn30" --json

# 4. Audit source resolution for a 24x36 in print
digital-asset-forge dpi --width 7200 --height 10800 --target-w 24 --target-h 36 --json
```

```mermaid
flowchart LR
    A[Browser UI<br/>public/] --> B[Loopback daemon<br/>server.py :8118]
    C[CLI<br/>bin/digital-asset-forge] --> B
    D[TUI<br/>bin/digital-asset-forge-tui] --> B
    E[Agent via MCP<br/>Model Context Protocol<br/>stdio JSON-RPC 2.0] --> F[mcp_server.py<br/>6 forge_* tools]
    F --> G[src modules<br/>ratios / pack / guide / etsy]
    B --> G
    G --> H[ZIP bundle<br/>manifest + guide + listing]
```

## What It Does

Digital Asset Forge formats wall-art packs for Etsy, Shopify, Gumroad, and direct download stores. It runs locally with no cloud uploads and no third-party Python dependencies:

- **5-ratio 300 DPI synthesizer**: Frames local PNG/JPG/WebP artwork (via browser FileReader) or procedural starters across `2:3`, `3:4`, `4:5`, `11:14`, and `ISO A1-A5`, with Crop-to-Fill or Fit-with-Mat-Border compositing and PNG downloads.
- **Etsy ZIP packing and real `.zip` export**: Packs all 5 ratios plus the buyer printing guide into Etsy-compliant archives (20 MB per-file cap; greedy planner targets an 18.0 MB bin cap) and builds a downloadable `.zip` (`manifest.json`, `PRINTING_GUIDE.md`, `etsy_listing.json`) via `POST /api/export_bundle` (stdlib `zipfile`, in-memory) or a pure-JS PKZIP fallback.
- **Buyer printing guide and 13-tag Etsy copy**: Generates `PRINTING_GUIDE.md` instructions, 13 Etsy tags (each `<= 20` characters), listing copy, and fee/margin economics.
- **300 DPI source auditor**: Grades source pixel dimensions against physical print sizes (`MUSEUM_GRADE`, `COMMERCIAL_EXCELLENT`, `ACCEPTABLE`, `DEFICIENT`).

### Supported 300 DPI ratio families

Source: `src/digital_asset_forge/ratios.py`.

| Ratio key | Master print size | Master 300 DPI resolution | Est. JPEG Q92 | Compatible frame sizes |
| :--- | :--- | :---: | :--- |
| `2x3` | `24" x 36"` | `7200 x 10800 px` | `11.9 MB` | `4x6`, `6x9`, `8x12`, `10x15`, `12x18`, `16x24`, `20x30`, `24x36` in |
| `3x4` | `18" x 24"` | `5400 x 7200 px` | `5.9 MB` | `6x8`, `9x12`, `12x16`, `15x20`, `18x24` in |
| `4x5` | `16" x 20"` | `4800 x 6000 px` | `4.4 MB` | `4x5`, `8x10`, `12x15`, `16x20` in |
| `11x14` | `11" x 14"` | `3300 x 4200 px` | `2.1 MB` | `11x14`, `22x28` in |
| `iso` | `A1 (594 x 841 mm)` | `7016 x 9933 px` | `10.6 MB` | `A5`, `A4`, `A3`, `A2`, `A1`, `5x7` in |

## CLI Reference

Source: `src/digital_asset_forge/cli.py`, `bin/digital-asset-forge`, `bin/digital-asset-forge-tui`.

| Command | Result |
| :--- | :--- |
| `digital-asset-forge --version` | Print installed version (`2.7.0`) |
| `digital-asset-forge status --json` | Service status, ratio count, MCP tool count, daemon state |
| `digital-asset-forge manifest --title T --artist A --json` | Multi-ratio pack manifest and Etsy ZIP plan |
| `digital-asset-forge guide --title T --shop S` | Customer printing guide (Markdown or `--json`) |
| `digital-asset-forge etsy --title T --niche geometric --price 6.99 --json` | Listing title, 13 tags, fee/margin economics |
| `digital-asset-forge dpi --width 7200 --height 10800 --target-w 24 --target-h 36 --json` | DPI audit (`MUSEUM_GRADE` … `DEFICIENT`) |
| `digital-asset-forge server --host 127.0.0.1 --port 8118` | Launch HTTP daemon and Web UI |
| `digital-asset-forge desktop --dry-run --json` | Print resolved workstation URL payload without opening a browser |
| `digital-asset-forge mcp` | Run Model Context Protocol stdio server (6 `forge_*` tools) |
| `digital-asset-forge-tui --once` / `--status` / `--json` | Braille dashboard: one-shot render, daemon status, or JSON |
| `PYTHONPATH=src python3 -m digital_asset_forge.mcp_server` | Same MCP server without the installed wrapper |

Niche choices for `etsy`: `abstract`, `botanical`, `landscape`, `geometric`.

## Local API Reference

Source: `src/digital_asset_forge/server.py`. Base: `http://127.0.0.1:8118`. Guards: loopback `Host` allowlist (`127.0.0.1`, `localhost`, `[::1]`), exact-port CORS (`:8118`, `:3000`), `X-Frame-Options` / `X-Content-Type-Options` / `Referrer-Policy` / loopback `Content-Security-Policy`, `1 MiB` (`1048576` B) POST cap (`413`), strict JSON validation (`400`).

| Method | Path | Result |
| :--- | :--- | :--- |
| `GET` / `HEAD` | `/health`, `/api/health` | Service status, version (`2.7.0`), port, uptime |
| `GET` / `HEAD` | `/api/stats` | Session telemetry counters and uptime |
| `GET` / `HEAD` | `/api/ratios` | Full 5-family 300 DPI ratio table |
| `POST` | `/api/generate_pack` | Pack manifest + ZIP split (`artwork_title`, `artist_name`) |
| `POST` | `/api/printing_guide` | Printing guide payload (`artwork_title`, `shop_name`) |
| `POST` | `/api/etsy_copy` | Title, 13 tags, fee/margin (`artwork_title`, `niche`, `retail_price_usd`) |
| `POST` | `/api/validate_dpi` | DPI audit (`pixel_width`, `pixel_height`, `target_width_inches`, `target_height_inches`) |
| `POST` | `/api/export_bundle` | In-memory `.zip` (`manifest.json`, `PRINTING_GUIDE.md`, `etsy_listing.json`) |

MCP tools over stdio JSON-RPC 2.0: `forge_calculate_ratios`, `forge_generate_art_pack_manifest`, `forge_create_printing_guide`, `forge_generate_etsy_listing`, `forge_validate_image_dpi`, `forge_optimize_zip_split`.

Note: the workstation UI uses a local dual-theme stylesheet with zero external imports (no Google Material 3 dependency; zero-egress).

## Testing and Verification

```bash
PYTHONPATH=src pytest -q
node --test tests/test_frontend_engine.mjs
```

`npm test` (in `package.json`) runs both lines in sequence. `npm run serve` runs `python3 server.py --port 8118`.

<details>
<summary>Repository tree</summary>

```
digital-asset-forge/
├── server.py                              # Daemon entrypoint (127.0.0.1:8118)
├── bin/
│   ├── digital-asset-forge                # CLI wrapper (/opt/digital-asset-forge + repo)
│   └── digital-asset-forge-tui            # Braille 5-ratio and :8118 dashboard TUI
├── src/digital_asset_forge/
│   ├── ratios.py                          # 300 DPI tables, DPI audit, centered crop math
│   ├── pack_generator.py                  # Manifest and greedy 18 MB ZIP planner
│   ├── printing_guide.py                  # Markdown and JSON printing guide
│   ├── etsy_copywriter.py                 # Title, 13 tags (<=20 chars), fee calculator
│   ├── server.py                          # Threaded HTTP server (Host/CORS/CSP/1MiB/ZIP)
│   ├── mcp_server.py                      # JSON-RPC 2.0 stdio MCP server (6 forge_* tools)
│   └── cli.py                             # CLI (status, manifest, guide, etsy, dpi, server, desktop, mcp)
├── public/                                # Dual-theme workstation UI + forge-engine.js
└── tests/                                 # Security, API, ZIP, MCP, CLI, JS engine tests
```

</details>

## Support and License

Digital Asset Forge is free and open-access software under the MIT License with zero paywalls.

- [Buy Us a Coffee (Stripe)](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)
- Solana tip: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`

Engineered by Neal Frazier Tech (`@1nc0gn30`) • NullAI Platform (`https://nullai.tech`).
