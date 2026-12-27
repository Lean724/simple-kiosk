# Simple Kiosk for Home Assistant

[![Home Assistant Marketplace](https://img.shields.io/badge/Home%20Assistant-Marketplace-41BDF5.svg)](https://github.com/hacs/default)
[![Release](https://img.shields.io/github/v/release/Lean724/simple-kiosk?color=green)](https://github.com/Lean724/simple-kiosk/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Turn any Home Assistant dashboard into a **clean, 100% fullscreen wallpanel**—with **zero URL parameters**, **instant real-time switches per dashboard**, and an optional **sidebar control panel** to manage all your displays from one place.

Ideal for wall-mounted tablets, desktop displays, and battery-powered E-ink screens.

![Simple Kiosk Quick-Configuration Panel](images/simple-kiosk-panel.jpg)

---

## Why You'll Love It

- **Automatic Dashboard Sync:** Install Simple Kiosk once and every dashboard (*Overview*, *Tablet*, *E-ink*, etc.) gets its own device automatically. Create, rename, or delete a dashboard and Simple Kiosk keeps everything in sync in real time.
- **Quick-Configuration Sidebar Panel:** Enable the optional admin-only sidebar panel to search, filter, and toggle fullscreen settings across all your dashboards on a single screen.
- **Real-Time Per-Dashboard Controls:** Every dashboard gets 8 persistent switches (remembered across restarts) that take effect immediately without reloading the browser:
  - **Kiosk mode** — master on/off switch
  - **Exclude administrators** — keeps navigation visible for admins while editing (`on` by default)
  - **Hide top header** — removes the top app bar
  - **Hide left sidebar** — completely collapses the sidebar and divider across modern Home Assistant layouts
  - **Edge-to-edge mode** — removes outer dashboard margins for maximum screen space
  - **Hide notifications** — suppresses popup toast notifications
  - **Browser fullscreen** — enters native browser fullscreen on first touch or keypress
  - **Keep screen awake** — prevents the display from sleeping while viewing the dashboard
- **Zero Setup Friction:** No manual frontend resources or query strings to maintain.
- **E-ink & Battery Friendly:** Completely event-driven with zero background polling and zero animations.

<!-- ha-marketplace:exclude-start -->
---

## Installation

### Home Assistant Marketplace (Recommended)

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Lean724&repository=simple-kiosk&category=integration)

1. In Home Assistant, open **Settings → Marketplace** *(or **HACS** on older versions)*.
2. Search for **Simple Kiosk** and click **Install** *(or **Download**)*.
3. Restart Home Assistant.
4. Go to **Settings → Devices & Services → Add Integration → Simple Kiosk** and choose whether to enable the admin sidebar panel.

<details>
<summary>Manual Installation</summary>

1. Copy `custom_components/simple_kiosk` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.
3. Add **Simple Kiosk** from **Settings → Devices & Services → Add Integration**.

</details>
<!-- ha-marketplace:exclude-end -->

---

## Automation Ideas

Because every dashboard option is a standard Home Assistant `switch` entity, you can automate your wallpanels effortlessly:

- **Guest mode lockdown:** Automatically enable kiosk mode on living-room tablets whenever guests arrive.
- **One-tap maintenance mode:** Toggle kiosk mode off from a physical button or admin phone when you need to tweak a tablet dashboard.
- **Nighttime screen behavior:** Turn off **Keep screen awake** at bedtime so wall displays can sleep overnight, and re-enable it in the morning.

<details>
<summary>Example Automation: Enable Kiosk Mode When Guest Mode Turns On</summary>

```yaml
alias: Tablet - Enable Kiosk in Guest Mode
trigger:
  - platform: state
    entity_id: input_boolean.guest_mode
    to: "on"
action:
  - action: switch.turn_on
    target:
      entity_id: switch.tablet_kiosk_mode
```

</details>

<details>
<summary>Browser Notes (Fullscreen & Wake Lock)</summary>

- **Browser Fullscreen:** Modern browsers require one user gesture (tap, click, or keypress) before entering native fullscreen. Simple Kiosk automatically requests it on the first interaction.
- **Keep Screen Awake:** Requires HTTPS or `localhost`. On plain HTTP or unsupported browsers, it degrades silently without errors.

</details>

---

## Supported Languages

Full support across **10 languages**:
English (`en`), Español (`es`), 简体中文 (`zh-Hans`), Deutsch (`de`), Italiano (`it`), Français (`fr`), Português (`pt`), Русский (`ru`), Polski (`pl`), and Nederlands (`nl`).

## License

MIT License — see [LICENSE](LICENSE).
