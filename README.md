# Simple Kiosk for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)
[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Lean724&repository=simple-kiosk&category=integration)

A lightweight, native Home Assistant integration to turn any dashboard into a **100% fullscreen wallpanel** (desktop browsers, tablets, wall displays, and E-ink screens) with **zero URL parameters**, **per-dashboard real-time `switch` entities**, and an optional **quick-configuration sidebar panel**.

![Simple Kiosk Quick-Configuration Panel](images/simple-kiosk-panel.jpg)

## Features

- **Automatic live dashboard sync:** Add Simple Kiosk once and it automatically creates one **Device per dashboard** (e.g., *Overview*, *Eink*, *Tablet*). Creating, renaming, or deleting dashboards in Home Assistant automatically adds, updates, or cleans up their devices and entities in real time—no reload required.
- **Optional Quick-Configuration Sidebar Panel:** During setup (or anytime in integration Options), enable the admin-only **Simple Kiosk** sidebar panel to view, filter, and toggle every dashboard's fullscreen settings from a single screen.
- **Independent per-dashboard entities:** Each dashboard gets 8 persistent `switch` entities (`RestoreEntity`) that apply immediately without reloading the browser:
  - **Kiosk mode** (master toggle — `off` by default)
  - **Exclude administrators** (`on` by default so admin users never lose navigation while editing)
  - **Hide top header** (`on` by default)
  - **Hide left sidebar** (`on` by default, fully collapsing the sidebar width and divider border in both HA 2024–2025 MDC and HA 2026 Web Awesome layouts)
  - **Edge-to-edge mode** (remove outer dashboard margins/padding — `on` by default)
  - **Hide notifications** (hide popup toast notifications — `off` by default)
  - **Browser fullscreen** (request browser Fullscreen API on first touch — `off` by default)
  - **Keep screen awake** (Screen Wake Lock API — `off` by default)
- **Automatic frontend injection:** No manual Lovelace resource configuration or URL parameters required.
- **E-ink friendly:** Event-driven frontend script with zero polling timers and zero CSS animations.
- **Full 10-language support:** `en`, `es`, `zh-Hans`, `de`, `it`, `fr`, `pt`, `ru`, `pl`, `nl`.

## Installation

### Via HACS (Recommended)

1. Open **HACS** in Home Assistant.
2. Search for **Simple Kiosk** and click **Download**.
3. Restart Home Assistant.

*(Alternatively, click the **Open in HACS** button at the top of this page, or add `https://github.com/Lean724/simple-kiosk` as a **Custom repository** with category **Integration**.)*

### Manual Installation

1. Copy `custom_components/simple_kiosk` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.

## Setup & Usage

1. Go to **Settings → Devices & Services → Add Integration → Simple Kiosk**.
2. Choose whether to enable the **Simple Kiosk** quick-configuration panel in the sidebar (admins only).
3. Open the **Simple Kiosk** panel in the sidebar—or open **Settings → Devices & Services → Simple Kiosk**—to configure each dashboard independently and toggle **Kiosk mode** on or off in real time.

## Notes & Browser Limitations

- **Browser Fullscreen API:** Modern browsers require at least one user gesture (tap or click) before entering native fullscreen mode. When enabled, Simple Kiosk requests fullscreen on the first touch or keypress.
- **Screen Wake Lock API:** Requires a secure context (`HTTPS` or `localhost`). On plain HTTP or unsupported browsers it degrades silently without errors.

## License

MIT License — see [LICENSE](LICENSE).
