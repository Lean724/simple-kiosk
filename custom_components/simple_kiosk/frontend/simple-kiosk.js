/**
 * Simple Kiosk — Frontend runtime for Home Assistant.
 * Auto-injected by custom_components/simple_kiosk.
 * Zero external dependencies, event-driven (E-ink friendly, no polling loops).
 */

const STYLE_ATTR = "data-simple-kiosk";
const WS_GET_CONFIG = "simple_kiosk/get_config";
const EVENT_UPDATED = "simple_kiosk_updated";

/**
 * Extract the Home Assistant dashboard url_path from a browser pathname.
 * Examples:
 *   "/" -> "lovelace"
 *   "/lovelace/0" -> "lovelace"
 *   "/dashboard-eink/0" -> "dashboard-eink"
 *   "/eink" -> "eink"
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
 * Evaluate all configured profiles against current user and dashboard.
 */
export function evaluateKioskState(profiles, context) {
  const result = {
    active: false,
    hideHeader: false,
    hideSidebar: false,
    removePadding: false,
    hideNotifications: false,
    browserFullscreen: false,
    wakeLock: false,
  };

  if (!Array.isArray(profiles) || profiles.length === 0) {
    return result;
  }

  const userId = context?.userId ?? "";
  const isAdmin = Boolean(context?.isAdmin);
  const dashboardPath = (context?.dashboardPath || "lovelace").toLowerCase();

  for (const profile of profiles) {
    if (!profile || !profile.enabled) {
      continue;
    }

    if (profile.exclude_admins && isAdmin) {
      continue;
    }

    const targetUsers = Array.isArray(profile.target_users)
      ? profile.target_users
      : [];
    if (targetUsers.length > 0 && !targetUsers.includes(userId)) {
      continue;
    }

    const applyAll = Boolean(profile.apply_to_all_dashboards);
    const dashboards = Array.isArray(profile.dashboards)
      ? profile.dashboards
      : [];
    const dashboardMatches =
      applyAll ||
      dashboards.some(
        (d) => typeof d === "string" && d.toLowerCase() === dashboardPath
      );

    if (!dashboardMatches) {
      continue;
    }

    if (profile.hide_header) result.hideHeader = true;
    if (profile.hide_sidebar) result.hideSidebar = true;
    if (profile.remove_padding) result.removePadding = true;
    if (profile.hide_notifications) result.hideNotifications = true;
    if (profile.browser_fullscreen) result.browserFullscreen = true;
    if (profile.wake_lock) result.wakeLock = true;
  }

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
 */
export function buildMainStyles(state) {
  if (!state.hideSidebar) {
    return "";
  }
  return `
    :host {
      --mdc-drawer-width: 0px !important;
      --app-drawer-width: 0px !important;
    }
    ha-drawer {
      --mdc-drawer-width: 0px !important;
    }
    ha-sidebar {
      display: none !important;
      width: 0px !important;
      min-width: 0px !important;
    }
    partial-panel-resolver {
      margin-left: 0px !important;
      margin-inline-start: 0px !important;
      width: 100% !important;
      max-width: 100% !important;
    }
  `;
}

/**
 * CSS injected into ha-drawer shadowRoot to eliminate left sidebar gap cleanly.
 */
export function buildDrawerStyles(state) {
  if (!state.hideSidebar) {
    return "";
  }
  return `
    .mdc-drawer {
      display: none !important;
      width: 0px !important;
    }
    .mdc-drawer-scrim {
      display: none !important;
    }
    .mdc-drawer-app-content {
      margin-left: 0px !important;
      margin-inline-start: 0px !important;
      width: 100% !important;
      max-width: 100% !important;
      padding-left: 0px !important;
      padding-inline-start: 0px !important;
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

class SimpleKioskController {
  constructor() {
    this._profiles = [];
    this._state = evaluateKioskState([], {});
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
      this._profiles = Array.isArray(response?.profiles)
        ? response.profiles
        : [];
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

    this._state = evaluateKioskState(this._profiles, {
      userId: user?.id ?? "",
      isAdmin: Boolean(user?.is_admin),
      dashboardPath,
    });

    const main = this._haEl?.shadowRoot?.querySelector("home-assistant-main");
    if (main?.shadowRoot) {
      applyStyleToRoot(main.shadowRoot, buildMainStyles(this._state));

      const drawer = main.shadowRoot.querySelector("ha-drawer");
      if (drawer?.shadowRoot) {
        applyStyleToRoot(drawer.shadowRoot, buildDrawerStyles(this._state));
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
