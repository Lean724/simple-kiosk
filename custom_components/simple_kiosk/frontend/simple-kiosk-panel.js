/**
 * Simple Kiosk — Quick-Configuration Sidebar Panel for Home Assistant.
 * Registered optionally via panel_custom when "create_panel" is enabled.
 * Zero external dependencies, 10-language i18n, live switch entity control.
 */

const WS_GET_CONFIG = "simple_kiosk/get_config";
const EVENT_UPDATED = "simple_kiosk_updated";

const PANEL_TRANSLATIONS = {
  en: {
    title: "Simple Kiosk",
    subtitle: "Quick fullscreen configuration per dashboard",
    search: "Filter dashboards...",
    activeCount: "active",
    open: "Open",
    on: "ACTIVE",
    off: "OFF",
    empty: "No dashboards found.",
    kiosk_mode: "Kiosk mode",
    exclude_admins: "Exclude administrators",
    hide_header: "Hide top header",
    hide_sidebar: "Hide left sidebar",
    remove_padding: "Edge-to-edge mode",
    hide_notifications: "Hide notifications",
    browser_fullscreen: "Browser fullscreen",
    wake_lock: "Keep screen awake",
  },
  es: {
    title: "Simple Kiosk",
    subtitle: "Configuración rápida de pantalla completa por dashboard",
    search: "Filtrar dashboards...",
    activeCount: "activos",
    open: "Abrir",
    on: "ACTIVO",
    off: "INACTIVO",
    empty: "No se encontraron dashboards.",
    kiosk_mode: "Modo kiosk",
    exclude_admins: "Excluir administradores",
    hide_header: "Ocultar barra superior",
    hide_sidebar: "Ocultar barra lateral",
    remove_padding: "Modo borde a borde",
    hide_notifications: "Ocultar notificaciones",
    browser_fullscreen: "Pantalla completa del navegador",
    wake_lock: "Mantener pantalla encendida",
  },
  "zh-Hans": {
    title: "Simple Kiosk",
    subtitle: "按仪表板快速配置全屏模式",
    search: "筛选仪表板...",
    activeCount: "已启用",
    open: "打开",
    on: "已启用",
    off: "关闭",
    empty: "未找到仪表板。",
    kiosk_mode: "信息亭模式",
    exclude_admins: "排除管理员",
    hide_header: "隐藏顶部标题栏",
    hide_sidebar: "隐藏左侧边栏",
    remove_padding: "无边距模式",
    hide_notifications: "隐藏通知",
    browser_fullscreen: "浏览器全屏",
    wake_lock: "保持屏幕常亮",
  },
  de: {
    title: "Simple Kiosk",
    subtitle: "Schnelle Vollbild-Konfiguration pro Dashboard",
    search: "Dashboards filtern...",
    activeCount: "aktiv",
    open: "Öffnen",
    on: "AKTIV",
    off: "AUS",
    empty: "Keine Dashboards gefunden.",
    kiosk_mode: "Kiosk-Modus",
    exclude_admins: "Administratoren ausschließen",
    hide_header: "Kopfzeile ausblenden",
    hide_sidebar: "Seitenleiste ausblenden",
    remove_padding: "Randloser Modus",
    hide_notifications: "Benachrichtigungen ausblenden",
    browser_fullscreen: "Browser-Vollbild",
    wake_lock: "Bildschirm aktiv halten",
  },
  it: {
    title: "Simple Kiosk",
    subtitle: "Configurazione rapida schermo intero per dashboard",
    search: "Filtra dashboard...",
    activeCount: "attive",
    open: "Apri",
    on: "ATTIVO",
    off: "OFF",
    empty: "Nessuna dashboard trovata.",
    kiosk_mode: "Modalità kiosk",
    exclude_admins: "Escludi amministratori",
    hide_header: "Nascondi barra superiore",
    hide_sidebar: "Nascondi barra laterale",
    remove_padding: "Modalità bordo a bordo",
    hide_notifications: "Nascondi notifiche",
    browser_fullscreen: "Schermo intero del browser",
    wake_lock: "Mantieni schermo attivo",
  },
  fr: {
    title: "Simple Kiosk",
    subtitle: "Configuration rapide plein écran par tableau de bord",
    search: "Filtrer les tableaux de bord...",
    activeCount: "actifs",
    open: "Ouvrir",
    on: "ACTIF",
    off: "INACTIF",
    empty: "Aucun tableau de bord trouvé.",
    kiosk_mode: "Mode kiosque",
    exclude_admins: "Exclure les administrateurs",
    hide_header: "Masquer la barre supérieure",
    hide_sidebar: "Masquer la barre latérale",
    remove_padding: "Mode bord à bord",
    hide_notifications: "Masquer les notifications",
    browser_fullscreen: "Plein écran du navigateur",
    wake_lock: "Garder l'écran allumé",
  },
  pt: {
    title: "Simple Kiosk",
    subtitle: "Configuração rápida de tela cheia por painel",
    search: "Filtrar painéis...",
    activeCount: "ativos",
    open: "Abrir",
    on: "ATIVO",
    off: "INATIVO",
    empty: "Nenhum painel encontrado.",
    kiosk_mode: "Modo quiosque",
    exclude_admins: "Excluir administradores",
    hide_header: "Ocultar barra superior",
    hide_sidebar: "Ocultar barra lateral",
    remove_padding: "Modo borda a borda",
    hide_notifications: "Ocultar notificações",
    browser_fullscreen: "Tela cheia do navegador",
    wake_lock: "Manter a tela ativa",
  },
  ru: {
    title: "Simple Kiosk",
    subtitle: "Быстрая настройка полноэкранного режима по панелям",
    search: "Фильтр панелей...",
    activeCount: "активно",
    open: "Открыть",
    on: "ВКЛ",
    off: "ВЫКЛ",
    empty: "Панели не найдены.",
    kiosk_mode: "Режим киоска",
    exclude_admins: "Исключить администраторов",
    hide_header: "Скрыть верхнюю панель",
    hide_sidebar: "Скрыть боковую панель",
    remove_padding: "Режим без отступов",
    hide_notifications: "Скрыть уведомления",
    browser_fullscreen: "Полноэкранный режим браузера",
    wake_lock: "Не выключать экран",
  },
  pl: {
    title: "Simple Kiosk",
    subtitle: "Szybka konfiguracja pełnego ekranu dla każdego pulpitu",
    search: "Filtruj pulpity...",
    activeCount: "aktywne",
    open: "Otwórz",
    on: "AKTYWNY",
    off: "WYŁ",
    empty: "Nie znaleziono pulpitów.",
    kiosk_mode: "Tryb kiosku",
    exclude_admins: "Wyklucz administratorów",
    hide_header: "Ukryj górny pasek",
    hide_sidebar: "Ukryj pasek boczny",
    remove_padding: "Tryb od krawędzi do krawędzi",
    hide_notifications: "Ukryj powiadomienia",
    browser_fullscreen: "Pełny ekran przeglądarki",
    wake_lock: "Utrzymuj ekran włączony",
  },
  nl: {
    title: "Simple Kiosk",
    subtitle: "Snelle configuratie voor volledig scherm per dashboard",
    search: "Dashboards filteren...",
    activeCount: "actief",
    open: "Openen",
    on: "ACTIEF",
    off: "UIT",
    empty: "Geen dashboards gevonden.",
    kiosk_mode: "Kioskmodus",
    exclude_admins: "Beheerders uitsluiten",
    hide_header: "Bovenste balk verbergen",
    hide_sidebar: "Zijbalk verbergen",
    remove_padding: "Rand-tot-randmodus",
    hide_notifications: "Meldingen verbergen",
    browser_fullscreen: "Browser volledig scherm",
    wake_lock: "Scherm wakker houden",
  },
};

const OPTION_KEYS = [
  "exclude_admins",
  "hide_header",
  "hide_sidebar",
  "remove_padding",
  "hide_notifications",
  "browser_fullscreen",
  "wake_lock",
];

export function resolvePanelLanguage(lang) {
  if (!lang || typeof lang !== "string") {
    return "en";
  }
  const normalized = lang.trim();
  if (PANEL_TRANSLATIONS[normalized]) {
    return normalized;
  }
  const lower = normalized.toLowerCase();
  if (lower.startsWith("zh")) {
    return "zh-Hans";
  }
  const base = lower.split(/[-_]/)[0];
  if (PANEL_TRANSLATIONS[base]) {
    return base;
  }
  return "en";
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

if (typeof HTMLElement !== "undefined") {
  class SimpleKioskPanel extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._hass = null;
      this._narrow = false;
      this._dashboards = {};
      this._filter = "";
      this._loaded = false;
      this._unsubscribe = null;
    }

    set hass(value) {
      const firstConnect = !this._hass && Boolean(value);
      this._hass = value;
      if (firstConnect) {
        this._init();
      } else if (this._loaded) {
        this._renderCards();
      }
    }

    set narrow(value) {
      this._narrow = Boolean(value);
      const menuBtn = this.shadowRoot?.querySelector("ha-menu-button");
      if (menuBtn) {
        menuBtn.narrow = this._narrow;
      }
    }

    disconnectedCallback() {
      if (typeof this._unsubscribe === "function") {
        this._unsubscribe();
        this._unsubscribe = null;
      }
    }

    async _init() {
      this._renderShell();
      await this._fetchConfig();

      if (this._hass?.connection?.subscribeEvents) {
        try {
          this._unsubscribe = await this._hass.connection.subscribeEvents(
            () => this._fetchConfig(),
            EVENT_UPDATED
          );
        } catch {
          // Non-fatal; hass state updates still refresh switches.
        }
      }
    }

    async _fetchConfig() {
      if (!this._hass?.connection) {
        return;
      }
      try {
        const res = await this._hass.connection.sendMessagePromise({
          type: WS_GET_CONFIG,
        });
        this._dashboards =
          res?.dashboards && typeof res.dashboards === "object"
            ? res.dashboards
            : {};
        this._loaded = true;
        this._renderCards();
      } catch {
        // Ignore transient WS errors.
      }
    }

    _t(key) {
      const lang = resolvePanelLanguage(this._hass?.language);
      return PANEL_TRANSLATIONS[lang]?.[key] ?? PANEL_TRANSLATIONS.en[key] ?? key;
    }

    _isOptionOn(dashCfg, optionKey) {
      const entityId = dashCfg?.entity_ids?.[optionKey];
      if (entityId && this._hass?.states?.[entityId]) {
        return this._hass.states[entityId].state === "on";
      }
      return Boolean(dashCfg?.[optionKey]);
    }

    async _toggleOption(dashboardKey, optionKey, desiredState) {
      const dashCfg = this._dashboards[dashboardKey];
      const entityId = dashCfg?.entity_ids?.[optionKey];
      if (!entityId || !this._hass) {
        return;
      }
      await this._hass.callService(
        "switch",
        desiredState ? "turn_on" : "turn_off",
        { entity_id: entityId }
      );
    }

    _renderShell() {
      this.shadowRoot.innerHTML = `
        <style>
          :host {
            display: block;
            min-height: 100vh;
            background: var(--primary-background-color, #fafafa);
            color: var(--primary-text-color, #212121);
            font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif);
            box-sizing: border-box;
          }
          .topbar {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px 20px;
            background: var(--app-header-background-color, var(--primary-color));
            color: var(--app-header-text-color, #fff);
            position: sticky;
            top: 0;
            z-index: 2;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
          }
          .topbar-title {
            font-size: 20px;
            font-weight: 500;
            line-height: 1.2;
          }
          .topbar-sub {
            font-size: 13px;
            opacity: 0.85;
          }
          .topbar-spacer {
            flex: 1;
          }
          .summary-pill {
            font-size: 12px;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.2);
          }
          .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
          }
          .toolbar {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 20px;
          }
          .search-input {
            width: 100%;
            max-width: 360px;
            padding: 10px 14px;
            border-radius: 10px;
            border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.14));
            background: var(--card-background-color, #fff);
            color: var(--primary-text-color, #212121);
            font-size: 14px;
            outline: none;
          }
          .search-input:focus {
            border-color: var(--primary-color, #03a9f4);
          }
          .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
            gap: 16px;
          }
          .card {
            background: var(--card-background-color, #fff);
            border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.12));
            border-radius: var(--ha-card-border-radius, 12px);
            overflow: hidden;
            display: flex;
            flex-direction: column;
          }
          .card.is-active {
            border-color: var(--primary-color, #03a9f4);
          }
          .card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 14px 16px;
            border-bottom: 1px solid var(--divider-color, rgba(0, 0, 0, 0.1));
          }
          .card-title-wrap {
            min-width: 0;
          }
          .card-title {
            font-size: 16px;
            font-weight: 600;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
          }
          .card-meta {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-top: 3px;
            font-size: 12px;
            color: var(--secondary-text-color, #727272);
          }
          .path-code {
            font-family: monospace;
            font-size: 11px;
            padding: 1px 6px;
            border-radius: 4px;
            background: var(--secondary-background-color, rgba(0, 0, 0, 0.06));
          }
          .open-link {
            color: var(--primary-color, #03a9f4);
            text-decoration: none;
            font-weight: 500;
          }
          .open-link:hover {
            text-decoration: underline;
          }
          .header-actions {
            display: flex;
            align-items: center;
            gap: 10px;
            flex-shrink: 0;
          }
          .status-badge {
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.5px;
            padding: 3px 8px;
            border-radius: 999px;
            background: var(--secondary-background-color, rgba(0, 0, 0, 0.08));
            color: var(--secondary-text-color, #666);
          }
          .status-badge.on {
            background: var(--primary-color, #03a9f4);
            color: #fff;
          }
          .card-body {
            padding: 8px 16px 12px;
            display: flex;
            flex-direction: column;
            gap: 2px;
          }
          .card:not(.is-active) .card-body {
            opacity: 0.72;
          }
          .option-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 7px 0;
            border-bottom: 1px solid var(--divider-color, rgba(0, 0, 0, 0.05));
            font-size: 14px;
          }
          .option-row:last-child {
            border-bottom: none;
          }
          .switch {
            position: relative;
            display: inline-block;
            width: 42px;
            height: 24px;
            flex-shrink: 0;
          }
          .switch input {
            opacity: 0;
            width: 0;
            height: 0;
          }
          .slider {
            position: absolute;
            cursor: pointer;
            inset: 0;
            background-color: var(--disabled-color, #bdbdbd);
            transition: background-color 0.15s;
            border-radius: 24px;
          }
          .slider::before {
            position: absolute;
            content: "";
            height: 18px;
            width: 18px;
            left: 3px;
            bottom: 3px;
            background-color: #fff;
            transition: transform 0.15s;
            border-radius: 50%;
          }
          input:checked + .slider {
            background-color: var(--primary-color, #03a9f4);
          }
          input:checked + .slider::before {
            transform: translateX(18px);
          }
          .empty {
            text-align: center;
            padding: 40px 16px;
            color: var(--secondary-text-color, #727272);
          }
        </style>
        <div class="topbar">
          <ha-menu-button></ha-menu-button>
          <div>
            <div class="topbar-title">${escapeHtml(this._t("title"))}</div>
            <div class="topbar-sub">${escapeHtml(this._t("subtitle"))}</div>
          </div>
          <div class="topbar-spacer"></div>
          <span class="summary-pill" id="summary"></span>
        </div>
        <div class="container">
          <div class="toolbar">
            <input
              id="search"
              class="search-input"
              type="search"
              placeholder="${escapeHtml(this._t("search"))}"
            />
          </div>
          <div class="grid" id="grid"></div>
        </div>
      `;

      const menuBtn = this.shadowRoot.querySelector("ha-menu-button");
      if (menuBtn) {
        menuBtn.hass = this._hass;
        menuBtn.narrow = this._narrow;
      }

      const searchInput = this.shadowRoot.querySelector("#search");
      searchInput?.addEventListener("input", (ev) => {
        this._filter = (ev.target?.value || "").trim().toLowerCase();
        this._renderCards();
      });

      const grid = this.shadowRoot.querySelector("#grid");
      grid?.addEventListener("change", (ev) => {
        const input = ev.target;
        if (!(input instanceof HTMLInputElement)) {
          return;
        }
        const dashKey = input.dataset.dashboard;
        const optKey = input.dataset.option;
        if (dashKey && optKey) {
          this._toggleOption(dashKey, optKey, input.checked);
        }
      });
    }

    _renderCards() {
      const grid = this.shadowRoot?.querySelector("#grid");
      const summary = this.shadowRoot?.querySelector("#summary");
      if (!grid) {
        return;
      }

      const entries = Object.entries(this._dashboards).sort(([, a], [, b]) =>
        String(a.title || a.dashboard).localeCompare(
          String(b.title || b.dashboard)
        )
      );

      let activeCount = 0;
      for (const [, cfg] of entries) {
        if (this._isOptionOn(cfg, "enabled")) {
          activeCount += 1;
        }
      }
      if (summary) {
        summary.textContent = `${activeCount}/${entries.length} ${this._t("activeCount")}`;
      }

      const filtered = entries.filter(([key, cfg]) => {
        if (!this._filter) {
          return true;
        }
        const title = String(cfg.title || "").toLowerCase();
        return title.includes(this._filter) || key.includes(this._filter);
      });

      if (filtered.length === 0) {
        grid.innerHTML = `<div class="empty">${escapeHtml(this._t("empty"))}</div>`;
        return;
      }

      grid.innerHTML = filtered
        .map(([key, cfg]) => {
          const enabled = this._isOptionOn(cfg, "enabled");
          const urlPath = cfg.dashboard || key;
          const rows = OPTION_KEYS.map((optKey) => {
            const checked = this._isOptionOn(cfg, optKey) ? "checked" : "";
            return `
              <div class="option-row">
                <span>${escapeHtml(this._t(optKey))}</span>
                <label class="switch">
                  <input
                    type="checkbox"
                    data-dashboard="${escapeHtml(key)}"
                    data-option="${escapeHtml(optKey)}"
                    ${checked}
                  />
                  <span class="slider"></span>
                </label>
              </div>
            `;
          }).join("");

          return `
            <section class="card ${enabled ? "is-active" : ""}">
              <div class="card-header">
                <div class="card-title-wrap">
                  <div class="card-title">${escapeHtml(cfg.title || urlPath)}</div>
                  <div class="card-meta">
                    <span class="path-code">/${escapeHtml(urlPath)}</span>
                    <a class="open-link" href="/${escapeHtml(urlPath)}" target="_blank" rel="noopener">
                      ${escapeHtml(this._t("open"))} ↗
                    </a>
                  </div>
                </div>
                <div class="header-actions">
                  <span class="status-badge ${enabled ? "on" : ""}">
                    ${escapeHtml(enabled ? this._t("on") : this._t("off"))}
                  </span>
                  <label class="switch" title="${escapeHtml(this._t("kiosk_mode"))}">
                    <input
                      type="checkbox"
                      data-dashboard="${escapeHtml(key)}"
                      data-option="enabled"
                      ${enabled ? "checked" : ""}
                    />
                    <span class="slider"></span>
                  </label>
                </div>
              </div>
              <div class="card-body">
                ${rows}
              </div>
            </section>
          `;
        })
        .join("");
    }
  }

  if (!customElements.get("simple-kiosk-panel")) {
    customElements.define("simple-kiosk-panel", SimpleKioskPanel);
  }
}
