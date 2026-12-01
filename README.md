<div align="center">
  <img src="assets/hero-banner.svg" alt="Digital Asset Forge Banner" width="100%" />
</div>

# Digital Asset Forge

High-resolution 300 DPI multi-ratio wall art pack generator, Etsy <=20 MB multi-ZIP packer, buyer printing guide builder, source DPI auditor, and 13-tag Etsy SEO copywriter.

- **Repository**: `https://github.com/1nc0gn30/digital-asset-forge`
- **Zoth Studio v2 Dossier**: `https://zoth.nullai.tech/tools/digital-asset-forge`
- **Local Workstation**: `http://127.0.0.1:8118`
- **Version**: `2.7.0`
- **Author**: Neal Frazier Tech (`@1nc0gn30`) • NullAI Platform (`https://nullai.tech`)
- **License**: MIT (100% free and open-access; zero paywalls)

---

## What It Does

Digital Asset Forge formats wall-art packs for Etsy, Shopify, Gumroad, and direct digital download stores without cloud uploads or third-party Python dependencies:

- **5-Ratio 300 DPI Synthesizer**: Frames local PNG/JPG/WebP artwork (via browser FileReader) or procedural fine-art starters across `2:3`, `3:4`, `4:5`, `11:14`, and `ISO A1-A5` with Crop-to-Fill or Fit-with-Mat-Border compositing and high-res PNG downloads.
- **Greedy <=20 MB Etsy ZIP Packing & Real `.zip` Export**: Packs all 5 ratios + buyer printing guide into 2 Etsy-compliant ZIP archives (`36.1 MB` combined under an `18.0 MB` bin-pack cap) and builds a downloadable `.zip` (`manifest.json`, `PRINTING_GUIDE.md`, `etsy_listing.json`) via `POST /api/export_bundle` (Python stdlib `zipfile` in-memory) or pure-JS PKZIP fallback.
- **Buyer Printing Guide & 13-Tag Etsy SEO**: Generates ready-to-bundle `PRINTING_GUIDE.md` instructions, 13 Etsy search tags (`<= 20` characters each), listing copy, and fee/margin economics.
- **300 DPI Source Quality Auditor**: Audits source pixel dimensions against physical target print sizes (`MUSEUM_GRADE`, `COMMERCIAL_EXCELLENT`, `ACCEPTABLE`, `DEFICIENT`).

### Supported 300 DPI Ratio Families

| Ratio Key | Master Print Size | Master 300 DPI Resolution | Est. JPEG Q92 | Compatible Frame Sizes |
| :--- | :--- | :--- | :---: | :--- |
| `2x3` | `24" x 36"` | `7200 x 10800 px` | `11.9 MB` | `4x6`, `6x9`, `8x12`, `10x15`, `12x18`, `16x24`, `20x30`, `24x36` in |
| `3x4` | `18" x 24"` | `5400 x 7200 px` | `5.9 MB` | `6x8`, `9x12`, `12x16`, `15x20`, `18x24` in |
| `4x5` | `16" x 20"` | `4800 x 6000 px` | `4.4 MB` | `4x5`, `8x10`, `12x15`, `16x20` in |
| `11x14` | `11" x 14"` | `3300 x 4200 px` | `2.1 MB` | `11x14`, `22x28` in |
| `iso` | `A1 (594 x 841 mm)` | `7016 x 9933 px` | `10.6 MB` | `A5`, `A4`, `A3`, `A2`, `A1`, `5x7` in |

---

## How It Works

```
digital-asset-forge/
├── server.py                              # Hardened loopback daemon entrypoint (127.0.0.1:8118)
├── bin/
│   ├── digital-asset-forge                # Portable CLI wrapper (/opt/digital-asset-forge + repo)
│   └── digital-asset-forge-tui            # Unicode U+2800 Braille 5-Ratio & :8118 Dashboard TUI
├── src/digital_asset_forge/
│   ├── ratios.py                          # 300 DPI dimension tables, DPI audit & centered crop math
│   ├── pack_generator.py                  # Multi-ratio manifest & greedy 18 MB Etsy ZIP planner
│   ├── printing_guide.py                  # Markdown & JSON customer printing guide generator
│   ├── etsy_copywriter.py                 # Title, 13 tags (<=20 chars), fee & margin calculator
│   ├── server.py                          # Threaded HTTP server (Host/CORS/CSP/1MiB/in-memory ZIP)
│   ├── mcp_server.py                      # JSON-RPC 2.0 stdio MCP server (6 forge_* tools)
│   └── cli.py                             # CLI (status, manifest, guide, etsy, dpi, server, desktop, mcp)
├── public/                                # Dual-theme zero-egress workstation UI + forge-engine.js
└── tests/                                 # Security, API, ZIP, MCP, CLI, and JS engine tests
```

### Hardened Loopback REST API (`http://127.0.0.1:8118`)

All endpoints enforce a strict loopback `Host` allowlist (`127.0.0.1`, `localhost`, `[::1]`), exact-port CORS (`:8118` and `:3000`), all 4 security headers (`X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, zero-egress loopback `Content-Security-Policy`), a `1 MiB` (`1048576` B) `POST` body cap (`413`), and strict JSON type/length validation (`400`).

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` / `HEAD` | `/health`, `/api/health` | Service health status, version (`2.7.0`), active port, and uptime |
| `GET` / `HEAD` | `/api/stats` | Thread-safe session telemetry counters and uptime |
| `GET` / `HEAD` | `/api/ratios` | Full 5-family 300 DPI ratio specification table |
| `POST` | `/api/generate_pack` | Generate multi-ratio pack manifest and 20 MB ZIP split (`artwork_title`, `artist_name`) |
| `POST` | `/api/printing_guide` | Generate structured customer printing guide (`artwork_title`, `shop_name`) |
| `POST` | `/api/etsy_copy` | Generate Etsy title, 13 tags (`<=20` chars), and fee/margin economics |
| `POST` | `/api/validate_dpi` | Audit effective DPI against physical target inches |
| `POST` | `/api/export_bundle` | Assemble real in-memory `.zip` (`manifest.json`, `PRINTING_GUIDE.md`, `etsy_listing.json`) |

---

## ZothOS CLI, TUI & MCP Commands

### Local Daemon & CLI

```bash
# Start local daemon on 127.0.0.1:8118
python3 server.py --host 127.0.0.1 --port 8118

# CLI inspection and pack generation
digital-asset-forge --version
digital-asset-forge status --json
digital-asset-forge manifest --title "Celestial Obsidian Horizon" --artist "1nc0gn30" --json
digital-asset-forge dpi --width 7200 --height 10800 --target-w 24 --target-h 36 --json
digital-asset-forge guide --title "Celestial Obsidian Horizon" --shop "NullAI Studio"
digital-asset-forge etsy --title "Celestial Obsidian Horizon" --niche geometric --price 6.99 --json
digital-asset-forge desktop --dry-run --json
```

### Unicode U+2800 Braille TUI

```bash
digital-asset-forge-tui --once
digital-asset-forge-tui --status
digital-asset-forge-tui --json
```

### MCP Stdio Server (6 Tools)

```bash
digital-asset-forge mcp
# or: PYTHONPATH=src python3 -m digital_asset_forge.mcp_server
```

Exposed JSON-RPC 2.0 MCP tools:
1. `forge_calculate_ratios` — Return all 5 wall art ratio families and 300 DPI dimensions.
2. `forge_generate_art_pack_manifest` — Build a multi-ratio file manifest and Etsy ZIP layout.
3. `forge_create_printing_guide` — Generate customer printing instructions and paper guidance.
4. `forge_generate_etsy_listing` — Produce Etsy title, 13 tags (`<=20` chars), and fee economics.
5. `forge_validate_image_dpi` — Audit source pixel dimensions (`MUSEUM_GRADE`, `COMMERCIAL_EXCELLENT`, `ACCEPTABLE`, `DEFICIENT`).
6. `forge_optimize_zip_split` — Compute multi-ZIP archive splits under 20 MB per archive.

---

## Testing & Verification

```bash
PYTHONPATH=src pytest -q
node --test tests/test_frontend_engine.mjs
```

---

## Support & License

Digital Asset Forge is 100% free and open-access software under the MIT License with zero paywalls.
- [Buy Us a Coffee (Stripe)](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)
- Solana Tip: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`

Engineered by Neal Frazier Tech (@1nc0gn30) • NullAI Platform (`https://nullai.tech`).
