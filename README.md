# Simple Kiosk for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

A lightweight, native Home Assistant integration to turn any dashboard into a **100% fullscreen wallpanel** (desktop browsers, tablets, wall displays, and E-ink screens) with **zero URL parameters** and **per-dashboard real-time `switch` entities**.

## Features

- **Automatic dashboard discovery:** Add Simple Kiosk once and it automatically creates one **Device per dashboard** (e.g., *Overview*, *Eink*, *Tablet*, etc.).
- **Independent per-dashboard entities:** Each dashboard gets 8 persistent `switch` entities (`RestoreEntity`) that take effect immediately without reloading the browser:
  - **Kiosk mode** (master toggle — `off` by default)
  - **Exclude administrators** (`on` by default so admin users never lose navigation while editing)
  - **Hide top header** (`on` by default)
  - **Hide left sidebar** (`on` by default, removing the entire 256px desktop drawer width and divider border)
  - **Edge-to-edge mode** (remove outer dashboard margins/padding — `on` by default)
  - **Hide notifications** (hide popup toast notifications — `off` by default)
  - **Browser fullscreen** (request browser Fullscreen API on first touch — `off` by default)
  - **Keep screen awake** (Screen Wake Lock API — `off` by default)
- **Automatic frontend injection:** No manual Lovelace resource configuration or URL parameters required.
- **E-ink friendly:** Event-driven frontend script with zero polling timers and zero CSS animations.
- **Full 10-language support:** `en`, `es`, `zh-Hans`, `de`, `it`, `fr`, `pt`, `ru`, `pl`, `nl`.

## Installation

### Via HACS (Custom Repository)

1. Open **HACS** → menu (`⋮`) → **Custom repositories**.
2. Add `https://github.com/Lean724/simple-kiosk` with category **Integration**.
3. Install **Simple Kiosk** and restart Home Assistant.

### Manual Installation

1. Copy `custom_components/simple_kiosk` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.

## Setup & Usage

1. Go to **Settings → Devices & Services → Add Integration → Simple Kiosk**.
2. Open **Settings → Devices & Services → Simple Kiosk** to see a dedicated device for each of your dashboards.
3. For any dashboard (e.g., *Eink*), adjust its configuration switches (`Exclude administrators`, `Hide top header`, `Hide left sidebar`, etc.) and toggle **Kiosk mode** `on` or `off` at any time.
4. Whenever you create a new dashboard in Home Assistant, simply **Reload** the Simple Kiosk integration to generate its device and switches automatically.

## License

MIT License — see [LICENSE](LICENSE).
