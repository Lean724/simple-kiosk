# Simple Kiosk for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

A lightweight, native Home Assistant integration to turn any dashboard into a **100% fullscreen wallpanel** (tablets, wall displays, and E-ink screens) with **zero URL parameters** and **real-time `switch` control**.

## Features

- **Automatic frontend injection:** No manual Lovelace resource configuration or URL query parameters required.
- **Native UI configuration:** Create multiple independent profiles (e.g., *Eink*, *Kitchen Tablet*) directly in **Settings → Devices & Services**.
- **Real-time `switch` entities:** Each profile creates a persistent `switch` entity (`RestoreEntity`). Turning it `off` immediately restores the header and sidebar on all connected wallpanels without reloading the page.
- **Safe admin bypass:** Enabled by default (`Never hide bars for administrators`) so you never lock yourself out while editing dashboards.
- **Granular targeting:** Apply to all dashboards or specific dashboards, and optionally limit to specific Home Assistant users.
- **100% fullscreen controls:**
  - Hide top header bar (`app-header`)
  - Hide left sidebar (`ha-drawer` / `ha-sidebar`)
  - Edge-to-edge mode (remove outer dashboard padding/margins)
  - Hide popup notifications (`toasts`)
  - Optional browser Fullscreen API (requested on first touch/interaction)
  - Optional Screen Wake Lock API (keeps display awake on supported HTTPS/localhost browsers)
- **E-ink friendly:** Event-driven frontend script with zero polling timers and zero CSS animations.
- **Full 10-language support:** `en`, `es`, `zh-Hans`, `de`, `it`, `fr`, `pt`, `ru`, `pl`, `nl`.

## Installation

### Via HACS (Recommended)

1. Open **HACS** in Home Assistant.
2. Search for **Simple Kiosk** (or add this repository as a **Custom repository** with category **Integration**).
3. Install **Simple Kiosk** and restart Home Assistant.

### Manual Installation

1. Copy `custom_components/simple_kiosk` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Simple Kiosk**.
3. Create a profile:
   - Give it a name (e.g., `Eink`).
   - Select one or more target dashboards (or enable **Apply to all dashboards**).
   - Keep **Never hide bars for administrators** enabled so admin users retain full navigation, or target a dedicated wallpanel user.
   - Choose which visual elements to hide (`Hide top header bar`, `Hide left sidebar`, `Edge-to-edge mode`, etc.).
4. Use the created `switch.<profile>_kiosk_mode` entity to toggle fullscreen mode on or off at any time from your phone, desktop, or automations.

## Notes & Browser Limitations

- **Browser Fullscreen API:** Modern browsers require a user gesture (tap or click) before entering native fullscreen mode. When enabled, Simple Kiosk requests fullscreen on the first touch/keypress.
- **Screen Wake Lock API:** Requires a secure context (`HTTPS` or `localhost`). On plain HTTP or unsupported browsers it degrades silently without errors.

## License

MIT License — see [LICENSE](LICENSE).
