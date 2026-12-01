import assert from "node:assert/strict";
import test from "node:test";
import {
  buildDrawerStyles,
  buildLovelaceStyles,
  buildMainStyles,
  buildNotificationStyles,
  buildViewStyles,
  evaluateKioskState,
  extractDashboardPath,
} from "../custom_components/simple_kiosk/frontend/simple-kiosk.js";
import { resolvePanelLanguage } from "../custom_components/simple_kiosk/frontend/simple-kiosk-panel.js";

test("extractDashboardPath parses Home Assistant URLs accurately", () => {
  assert.equal(extractDashboardPath("/"), "lovelace");
  assert.equal(extractDashboardPath(""), "lovelace");
  assert.equal(extractDashboardPath("/lovelace/0"), "lovelace");
  assert.equal(extractDashboardPath("/dashboard-eink/0"), "dashboard-eink");
  assert.equal(extractDashboardPath("/eink/"), "eink");
});

test("evaluateKioskState applies independent per-dashboard settings", () => {
  const dashboards = {
    "dashboard-eink": {
      enabled: true,
      exclude_admins: false,
      hide_header: true,
      hide_sidebar: true,
      remove_padding: true,
      hide_notifications: true,
      browser_fullscreen: false,
      wake_lock: true,
    },
    tablet: {
      enabled: true,
      exclude_admins: true,
      hide_header: true,
      hide_sidebar: false,
      remove_padding: false,
      hide_notifications: false,
      browser_fullscreen: true,
      wake_lock: false,
    },
    lovelace: {
      enabled: false,
      exclude_admins: true,
      hide_header: true,
      hide_sidebar: true,
      remove_padding: true,
      hide_notifications: false,
      browser_fullscreen: false,
      wake_lock: false,
    },
  };

  // Admin on Eink (exclude_admins=false) -> fullscreen active
  const einkAdmin = evaluateKioskState(dashboards, {
    isAdmin: true,
    dashboardPath: "dashboard-eink",
  });
  assert.equal(einkAdmin.active, true);
  assert.equal(einkAdmin.hideHeader, true);
  assert.equal(einkAdmin.hideSidebar, true);
  assert.equal(einkAdmin.removePadding, true);
  assert.equal(einkAdmin.hideNotifications, true);
  assert.equal(einkAdmin.wakeLock, true);

  // Admin on Tablet (exclude_admins=true) -> bars remain visible
  const tabletAdmin = evaluateKioskState(dashboards, {
    isAdmin: true,
    dashboardPath: "tablet",
  });
  assert.equal(tabletAdmin.active, false);

  // Non-admin on Tablet -> only header hidden + browserFullscreen, sidebar kept
  const tabletUser = evaluateKioskState(dashboards, {
    isAdmin: false,
    dashboardPath: "TABLET",
  });
  assert.equal(tabletUser.active, true);
  assert.equal(tabletUser.hideHeader, true);
  assert.equal(tabletUser.hideSidebar, false);
  assert.equal(tabletUser.browserFullscreen, true);

  // Disabled dashboard -> inactive
  const overviewUser = evaluateKioskState(dashboards, {
    isAdmin: false,
    dashboardPath: "lovelace",
  });
  assert.equal(overviewUser.active, false);
});

test("CSS builders override expanded desktop sidebar width, border, and margins cleanly", () => {
  const inactive = evaluateKioskState({}, {});
  assert.equal(buildMainStyles(inactive), "");
  assert.equal(buildDrawerStyles(inactive), "");
  assert.equal(buildLovelaceStyles(inactive), "");
  assert.equal(buildViewStyles(inactive), "");
  assert.equal(buildNotificationStyles(inactive), "");

  const full = {
    active: true,
    hideHeader: true,
    hideSidebar: true,
    removePadding: true,
    hideNotifications: true,
    browserFullscreen: false,
    wakeLock: false,
  };
  const mainCss = buildMainStyles(full);
  assert.match(mainCss, /:host\(\[expanded\]\)/);
  assert.match(mainCss, /--ha-sidebar-width:\s*0px !important/);
  assert.match(mainCss, /--mdc-drawer-width:\s*0px !important/);

  const drawerCss = buildDrawerStyles(full);
  assert.match(drawerCss, /wa-drawer/);
  assert.match(drawerCss, /\.sidebar-shell/);
  assert.match(drawerCss, /\.mdc-drawer--dismissible/);
  assert.match(drawerCss, /border-right:\s*none !important/);
  assert.match(drawerCss, /\.mdc-drawer-app-content/);

  assert.match(buildLovelaceStyles(full), /--header-height:\s*0px !important/);
  assert.match(buildViewStyles(full), /padding:\s*0px !important/);
  assert.match(buildNotificationStyles(full), /ha-toast/);
});

test("resolvePanelLanguage resolves regional variants and falls back to English", () => {
  assert.equal(resolvePanelLanguage("es-AR"), "es");
  assert.equal(resolvePanelLanguage("zh-CN"), "zh-Hans");
  assert.equal(resolvePanelLanguage("pt-BR"), "pt");
  assert.equal(resolvePanelLanguage("de"), "de");
  assert.equal(resolvePanelLanguage("ja"), "en");
  assert.equal(resolvePanelLanguage(undefined), "en");
});
