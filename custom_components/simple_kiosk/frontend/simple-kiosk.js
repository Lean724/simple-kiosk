/**
 * Simple Kiosk — Frontend runtime for Home Assistant.
 * Auto-injected by custom_components/simple_kiosk.
 * Compatible with HA 2024-2026+ (MDC drawer & Web Awesome / Lit ha-drawer).
 * Per-dashboard reactive configuration, zero external dependencies, E-ink friendly.
 */

const STYLE_ATTR = "data-simple-kiosk";
const HIDDEN_ATTR = "data-simple-kiosk-hidden";
const WS_GET_CONFIG = "simple_kiosk/get_config";
const EVENT_UPDATED = "simple_kiosk_updated";

const SIDEBAR_WIDTH_VARS = [
  "--ha-sidebar-width",
  "--mdc-drawer-width",
  "--app-drawer-width",
  "--sidebar-width",
  "--drawer-width",
];

/**
 * Extract the Home Assistant dashboard url_path from a browser pathname.
 */
export function extractDashboardPath(pathname) {
  if (!pathname || typeof pathname !== "string") {
    return "lovelace";
  }
  const cleaned = pathname.replace(/^\/+|\/+$/g, "");
  if (!cleaned) {
    return "lovelace";
  }
  const firstSegment = cleaned.split("/")[0];
  return firstSegment || "lovelace";
}

/**
 * Evaluate the active kiosk state for the current dashboard and user.
 */
export function evaluateKioskState(dashboardsMap, context) {
  const result = {
    active: false,
    hideHeader: false,
    hideSidebar: false,
    removePadding: false,
    hideNotifications: false,
    browserFullscreen: false,
    wakeLock: false,
  };

  if (!dashboardsMap || typeof dashboardsMap !== "object") {
    return result;
  }

  const isAdmin = Boolean(context?.isAdmin);
  const dashboardPath = (context?.dashboardPath || "lovelace").toLowerCase();
  const cfg = dashboardsMap[dashboardPath];

  if (!cfg || !cfg.enabled) {
    return result;
  }

  if (cfg.exclude_admins && isAdmin) {
    return result;
  }

  result.hideHeader = Boolean(cfg.hide_header);
  result.hideSidebar = Boolean(cfg.hide_sidebar);
  result.removePadding = Boolean(cfg.remove_padding);
  result.hideNotifications = Boolean(cfg.hide_notifications);
  result.browserFullscreen = Boolean(cfg.browser_fullscreen);
  result.wakeLock = Boolean(cfg.wake_lock);

  result.active =
    result.hideHeader ||
    result.hideSidebar ||
    result.removePadding ||
    result.hideNotifications ||
    result.browserFullscreen ||
    result.wakeLock;

  return result;
}

/**
 * CSS injected into home-assistant-main shadowRoot.
 * Overrides both legacy --mdc-drawer-width and HA 2026 --ha-sidebar-width.
 */
export function buildMainStyles(state) {
  if (!state.hideSidebar) {
    return "";
  }
  return `
    :host,
    :host([expanded]),
    :host([narrow]) {
      --ha-sidebar-width: 0px !important;
      --mdc-drawer-width: 0px !important;
      --app-drawer-width: 0px !important;
      --sidebar-width: 0px !important;
      --drawer-width: 0px !important;
    }
    ha-drawer,
    ha-drawer[open],
    ha-drawer[type="dismissible"],
    ha-drawer[type="standard"],
    ha-drawer[type="modal"] {
      --ha-sidebar-width: 0px !important;
      --mdc-drawer-width: 0px !important;
      --app-drawer-width: 0px !important;
      --sidebar-width: 0px !important;
      --drawer-width: 0px !important;
      --size: 0px !important;
    }
    ha-drawer::part(drawer),
    ha-drawer::part(sidebar),
    ha-drawer::part(panel) {
      display: none !important;
      width: 0px !important;
      border: none !important;
    }
    ha-sidebar {
      display: none !important;
      width: 0px !important;
      min-width: 0px !important;
      border: none !important;
      border-right: none !important;
      border-inline-end: none !important;
    }
    partial-panel-resolver,
    [slot="appContent"] {
      margin-left: 0px !important;
      margin-inline-start: 0px !important;
      padding-left: 0px !important;
      padding-inline-start: 0px !important;
      width: 100% !important;
      max-width: 100% !important;
    }
  `;
}

/**
 * CSS injected into ha-drawer (and nested wa-drawer / mwc-drawer) shadowRoot
 * to collapse both legacy MDC drawers and HA 2026 Web Awesome / Lit drawers.
 */
export function buildDrawerStyles(state) {
  if (!state.hideSidebar) {
    return "";
  }
  return `
    :host {
      --ha-sidebar-width: 0px !important;
      --mdc-drawer-width: 0px !important;
      --app-drawer-width: 0px !important;
      --sidebar-width: 0px !important;
      --drawer-width: 0px !important;
      --size: 0px !important;
    }
    aside,
    wa-drawer,
    .mdc-drawer,
    .mdc-drawer--open,
    .mdc-drawer--dismissible,
    .mdc-drawer--modal,
    .sidebar-shell,
    .sidebar,
    .drawer,
    [part="panel"],
    [part="drawer"] {
      display: none !important;
      width: 0px !important;
      min-width: 0px !important;
      max-width: 0px !important;
      flex: 0 0 0px !important;
      border: none !important;
      border-right: none !important;
      border-inline-end: none !important;
    }
    .mdc-drawer-scrim,
    [part="overlay"] {
      display: none !important;
    }
    .mdc-drawer-app-content,
    .mdc-drawer--open + .mdc-drawer-app-content,
    .mdc-drawer--dismissible.mdc-drawer--open + .mdc-drawer-app-content,
    .app-content,
    .content,
    .main,
    slot[name="appContent"] {
      margin-left: 0px !important;
      margin-inline-start: 0px !important;
      padding-left: 0px !important;
      padding-inline-start: 0px !important;
      width: 100% !important;
      max-width: 100% !important;
      flex: 1 1 100% !important;
      left: 0px !important;
    }
  `;
}

/**
 * CSS injected into hui-root shadowRoot for header hiding and edge-to-edge layout.
 */
export function buildLovelaceStyles(state) {
  const chunks = [];

  if (state.hideHeader) {
    chunks.push(`
      :host {
        --header-height: 0px !important;
      }
      .header,
      app-header,
      .toolbar,
      .edit-mode {
        display: none !important;
        height: 0px !important;
        min-height: 0px !important;
      }
      #view {
        min-height: 100vh !important;
        margin-top: 0px !important;
        padding-top: 0px !important;
      }
    `);
  }

  if (state.removePadding) {
    chunks.push(`
      #view {
        padding: 0px !important;
        margin: 0px !important;
      }
      hui-view-container,
      hui-view,
      hui-sections-view,
      hui-masonry-view,
      hui-panel-view {
        padding: 0px !important;
        margin: 0px !important;
      }
    `);
  }

  return chunks.join("\n");
}

/**
 * CSS injected into inner view shadowRoot when removePadding is active.
 */
export function buildViewStyles(state) {
  if (!state.removePadding) {
    return "";
  }
  return `
    :host {
      padding: 0px !important;
      margin: 0px !important;
    }
    .container,
    .wrapper,
    #columns {
      padding: 0px !important;
      margin: 0px !important;
      max-width: 100% !important;
    }
  `;
}

/**
 * CSS injected into notification-manager shadowRoot.
 */
export function buildNotificationStyles(state) {
  if (!state.hideNotifications) {
    return "";
  }
  return `
    ha-toast,
    mwc-snackbar,
    .mdc-snackbar {
      display: none !important;
    }
  `;
}

function applyStyleToRoot(shadowRoot, cssText) {
  if (!shadowRoot) {
    return;
  }
  const existing = shadowRoot.querySelector(`style[${STYLE_ATTR}]`);
  if (!cssText) {
    if (existing) {
      existing.remove();
    }
    return;
  }
  if (existing) {
    if (existing.textContent !== cssText) {
      existing.textContent = cssText;
    }
    return;
  }
  const styleEl = document.createElement("style");
  styleEl.setAttribute(STYLE_ATTR, "1");
  styleEl.textContent = cssText;
  shadowRoot.appendChild(styleEl);
}

function setSidebarVarsOnElement(el, hideSidebar) {
  if (!el?.style) {
    return;
  }
  for (const prop of SIDEBAR_WIDTH_VARS) {
    if (hideSidebar) {
      el.style.setProperty(prop, "0px", "important");
    } else {
      el.style.removeProperty(prop);
    }
  }
}

/**
 * Future-proof fallback: locate any element inside ha-drawer.shadowRoot
 * that wraps the default sidebar <slot> (and NOT slot[name="appContent"])
 * and collapse it cleanly, restoring it when hideSidebar turns off.
 */
function syncDrawerSidebarSlotContainers(drawerRoot, hideSidebar) {
  if (!drawerRoot) {
    return;
  }
  if (!hideSidebar) {
    const previouslyHidden = drawerRoot.querySelectorAll(`[${HIDDEN_ATTR}]`);
    for (const el of previouslyHidden) {
      el.style.removeProperty("display");
      el.style.removeProperty("width");
      el.style.removeProperty("min-width");
      el.style.removeProperty("border");
      el.removeAttribute(HIDDEN_ATTR);
    }
    return;
  }

  const defaultSlot = drawerRoot.querySelector("slot:not([name])");
  if (!defaultSlot) {
    return;
  }

  let current = defaultSlot.parentElement;
  while (current && current !== drawerRoot) {
    if (current.querySelector('slot[name="appContent"]')) {
      break;
    }
    current.setAttribute(HIDDEN_ATTR, "1");
    current.style.setProperty("display", "none", "important");
    current.style.setProperty("width", "0px", "important");
    current.style.setProperty("min-width", "0px", "important");
    current.style.setProperty("border", "none", "important");
    current = current.parentElement;
  }
}

class SimpleKioskController {
  constructor() {
    this._dashboards = {};
    this._state = evaluateKioskState({}, {});
    this._haEl = null;
    this._unsubscribeEvents = null;
    this._observers = [];
    this._applyScheduled = false;
    this._wakeLockSentinel = null;
    this._fullscreenRequestedByUs = false;
    this._gestureHandlerBound = this._onFirstGestureForFullscreen.bind(this);
    this._gestureListenerAttached = false;
  }

  start() {
    this._waitForHomeAssistant();
  }

  _waitForHomeAssistant(attempt = 0) {
    const haEl = document.querySelector("home-assistant");
    const hass = haEl?.hass;

    if (haEl && hass?.connection && hass?.user) {
      this._haEl = haEl;
      this._initWithHass(hass);
      return;
    }

    const delay = Math.min(250 * Math.pow(1.4, attempt), 3000);
    window.setTimeout(() => this._waitForHomeAssistant(attempt + 1), delay);
  }

  async _initWithHass(hass) {
    window.addEventListener("location-changed", () => this._scheduleApply());
    window.addEventListener("popstate", () => this._scheduleApply());
    document.addEventListener("visibilitychange", () =>
      this._handleVisibilityChange()
    );

    if (typeof hass.connection.addEventListener === "function") {
      hass.connection.addEventListener("ready", () => {
        this._refreshConfig();
      });
    }

    try {
      this._unsubscribeEvents = await hass.connection.subscribeEvents(
        () => this._refreshConfig(),
        EVENT_UPDATED
      );
    } catch {
      // Non-fatal: initial fetch still works.
    }

    this._observeDom();
    await this._refreshConfig();
  }

  async _refreshConfig() {
    const hass = this._haEl?.hass;
    if (!hass?.connection) {
      return;
    }
    try {
      const response = await hass.connection.sendMessagePromise({
        type: WS_GET_CONFIG,
      });
      this._dashboards =
        response?.dashboards && typeof response.dashboards === "object"
          ? response.dashboards
          : {};
      this._scheduleApply();
    } catch {
      // Ignore transient WS errors; reconnect handler will retry.
    }
  }

  _observeDom() {
    this._disconnectObservers();

    const main = this._haEl?.shadowRoot?.querySelector("home-assistant-main");
    if (main?.shadowRoot) {
      this._attachObserver(main.shadowRoot);
      const resolver = main.shadowRoot.querySelector("partial-panel-resolver");
      if (resolver) {
        this._attachObserver(resolver);
      }
    } else if (this._haEl?.shadowRoot) {
      this._attachObserver(this._haEl.shadowRoot);
    }
  }

  _attachObserver(target) {
    const observer = new MutationObserver(() => this._scheduleApply());
    observer.observe(target, { childList: true });
    this._observers.push(observer);
  }

  _disconnectObservers() {
    for (const obs of this._observers) {
      obs.disconnect();
    }
    this._observers = [];
  }

  _scheduleApply() {
    if (this._applyScheduled) {
      return;
    }
    this._applyScheduled = true;
    const run = () => {
      this._applyScheduled = false;
      this._applyNow();
    };
    if (typeof window.requestAnimationFrame === "function") {
      window.requestAnimationFrame(run);
    } else {
      window.setTimeout(run, 0);
    }
  }

  _applyNow() {
    const hass = this._haEl?.hass;
    const user = hass?.user;
    const dashboardPath = extractDashboardPath(window.location.pathname);

    const prevHideSidebar = this._state.hideSidebar;
    this._state = evaluateKioskState(this._dashboards, {
      isAdmin: Boolean(user?.is_admin),
      dashboardPath,
    });

    setSidebarVarsOnElement(this._haEl, this._state.hideSidebar);

    const main = this._haEl?.shadowRoot?.querySelector("home-assistant-main");
    if (main?.shadowRoot) {
      setSidebarVarsOnElement(main, this._state.hideSidebar);
      applyStyleToRoot(main.shadowRoot, buildMainStyles(this._state));

      const drawer = main.shadowRoot.querySelector("ha-drawer");
      if (drawer) {
        setSidebarVarsOnElement(drawer, this._state.hideSidebar);
        if (drawer.shadowRoot) {
          const drawerCss = buildDrawerStyles(this._state);
          applyStyleToRoot(drawer.shadowRoot, drawerCss);
          syncDrawerSidebarSlotContainers(
            drawer.shadowRoot,
            this._state.hideSidebar
          );

          const nestedDrawer = drawer.shadowRoot.querySelector(
            "wa-drawer, mwc-drawer"
          );
          if (nestedDrawer?.shadowRoot) {
            applyStyleToRoot(nestedDrawer.shadowRoot, drawerCss);
            syncDrawerSidebarSlotContainers(
              nestedDrawer.shadowRoot,
              this._state.hideSidebar
            );
          }
        }
      }

      const resolver = main.shadowRoot.querySelector("partial-panel-resolver");
      const lovelace = resolver?.querySelector("ha-panel-lovelace");
      const huiRoot = lovelace?.shadowRoot?.querySelector("hui-root");
      if (huiRoot?.shadowRoot) {
        applyStyleToRoot(huiRoot.shadowRoot, buildLovelaceStyles(this._state));

        const viewContainer = huiRoot.shadowRoot.querySelector(
          "hui-view-container, hui-view, hui-sections-view, hui-masonry-view"
        );
        if (viewContainer?.shadowRoot) {
          applyStyleToRoot(
            viewContainer.shadowRoot,
            buildViewStyles(this._state)
          );
          const innerView = viewContainer.shadowRoot.querySelector(
            "hui-sections-view, hui-masonry-view, hui-view"
          );
          if (innerView?.shadowRoot) {
            applyStyleToRoot(
              innerView.shadowRoot,
              buildViewStyles(this._state)
            );
          }
        }
      }
    }

    const notificationManager = this._haEl?.shadowRoot?.querySelector(
      "notification-manager"
    );
    if (notificationManager?.shadowRoot) {
      applyStyleToRoot(
        notificationManager.shadowRoot,
        buildNotificationStyles(this._state)
      );
    }

    if (prevHideSidebar !== this._state.hideSidebar) {
      window.setTimeout(() => {
        window.dispatchEvent(new Event("resize"));
      }, 60);
    }

    this._syncBrowserFullscreen();
    this._syncWakeLock();
  }

  _syncBrowserFullscreen() {
    if (this._state.browserFullscreen) {
      if (!document.fullscreenElement && !this._gestureListenerAttached) {
        this._gestureListenerAttached = true;
        document.addEventListener(
          "pointerdown",
          this._gestureHandlerBound,
          { once: true, passive: true }
        );
        document.addEventListener("keydown", this._gestureHandlerBound, {
          once: true,
        });
      }
    } else {
      this._detachFullscreenGestureListeners();
      if (this._fullscreenRequestedByUs && document.fullscreenElement) {
        this._fullscreenRequestedByUs = false;
        if (typeof document.exitFullscreen === "function") {
          document.exitFullscreen().catch(() => {});
        }
      }
    }
  }

  _onFirstGestureForFullscreen() {
    this._detachFullscreenGestureListeners();
    if (!this._state.browserFullscreen || document.fullscreenElement) {
      return;
    }
    if (typeof document.documentElement?.requestFullscreen === "function") {
      document.documentElement
        .requestFullscreen()
        .then(() => {
          this._fullscreenRequestedByUs = true;
        })
        .catch(() => {});
    }
  }

  _detachFullscreenGestureListeners() {
    if (!this._gestureListenerAttached) {
      return;
    }
    this._gestureListenerAttached = false;
    document.removeEventListener("pointerdown", this._gestureHandlerBound);
    document.removeEventListener("keydown", this._gestureHandlerBound);
  }

  async _syncWakeLock() {
    if (this._state.wakeLock) {
      if (
        !this._wakeLockSentinel &&
        document.visibilityState === "visible" &&
        navigator.wakeLock &&
        typeof navigator.wakeLock.request === "function"
      ) {
        try {
          this._wakeLockSentinel = await navigator.wakeLock.request("screen");
          this._wakeLockSentinel.addEventListener("release", () => {
            this._wakeLockSentinel = null;
          });
        } catch {
          // Graceful degradation on HTTP or unsupported browsers.
        }
      }
    } else if (this._wakeLockSentinel) {
      try {
        await this._wakeLockSentinel.release();
      } catch {
        // Ignore release errors.
      }
      this._wakeLockSentinel = null;
    }
  }

  _handleVisibilityChange() {
    if (document.visibilityState === "visible" && this._state.wakeLock) {
      this._syncWakeLock();
    }
  }
}

if (
  typeof window !== "undefined" &&
  typeof document !== "undefined" &&
  !window.__SIMPLE_KIOSK_INITIALIZED__
) {
  window.__SIMPLE_KIOSK_INITIALIZED__ = true;
  const controller = new SimpleKioskController();
  controller.start();
}
