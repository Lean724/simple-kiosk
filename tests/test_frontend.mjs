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

test("extractDashboardPath parses Home Assistant URLs accurately", () => {
  assert.equal(extractDashboardPath("/"), "lovelace");
  assert.equal(extractDashboardPath(""), "lovelace");
  assert.equal(extractDashboardPath("/lovelace/0"), "lovelace");
  assert.equal(extractDashboardPath("/dashboard-eink/0"), "dashboard-eink");
  assert.equal(extractDashboardPath("/eink/"), "eink");
});

test("evaluateKioskState respects enabled switch, admin exclusion, users, and dashboards", () => {
  const einkProfile = {
    entry_id: "1",
    name: "Eink",
    enabled: true,
    apply_to_all_dashboards: false,
    dashboards: ["dashboard-eink"],
    exclude_admins: true,
    target_users: [],
    hide_header: true,
    hide_sidebar: true,
    remove_padding: true,
    hide_notifications: true,
    browser_fullscreen: true,
    wake_lock: true,
  };

  // Non-admin on target dashboard -> active
  const wallpanelState = evaluateKioskState([einkProfile], {
    userId: "wallpanel-user",
    isAdmin: false,
    dashboardPath: "dashboard-eink",
  });
  assert.equal(wallpanelState.active, true);
  assert.equal(wallpanelState.hideHeader, true);
  assert.equal(wallpanelState.hideSidebar, true);
  assert.equal(wallpanelState.removePadding, true);
  assert.equal(wallpanelState.hideNotifications, true);
  assert.equal(wallpanelState.browserFullscreen, true);
  assert.equal(wallpanelState.wakeLock, true);

  // Admin on target dashboard with exclude_admins=true -> bars stay visible
  const adminState = evaluateKioskState([einkProfile], {
    userId: "admin-user",
    isAdmin: true,
    dashboardPath: "dashboard-eink",
  });
  assert.equal(adminState.active, false);
  assert.equal(adminState.hideHeader, false);
  assert.equal(adminState.hideSidebar, false);

  // Non-admin on a different dashboard -> bars stay visible
  const otherDashState = evaluateKioskState([einkProfile], {
    userId: "wallpanel-user",
    isAdmin: false,
    dashboardPath: "energy",
  });
  assert.equal(otherDashState.active, false);

  // Switch turned OFF -> bars immediately restored
  const disabledState = evaluateKioskState(
    [{ ...einkProfile, enabled: false }],
    {
      userId: "wallpanel-user",
      isAdmin: false,
      dashboardPath: "dashboard-eink",
    }
  );
  assert.equal(disabledState.active, false);
});

test("evaluateKioskState filters by target_users and merges multiple matching profiles", () => {
  const profiles = [
    {
      enabled: true,
      apply_to_all_dashboards: true,
      dashboards: [],
      exclude_admins: false,
      target_users: ["user-a"],
      hide_header: true,
      hide_sidebar: false,
      remove_padding: false,
      hide_notifications: false,
      browser_fullscreen: false,
      wake_lock: false,
    },
    {
      enabled: true,
      apply_to_all_dashboards: false,
      dashboards: ["eink"],
      exclude_admins: false,
      target_users: ["user-a"],
      hide_header: false,
      hide_sidebar: true,
      remove_padding: true,
      hide_notifications: false,
      browser_fullscreen: false,
      wake_lock: true,
    },
  ];

  const userA = evaluateKioskState(profiles, {
    userId: "user-a",
    isAdmin: true,
    dashboardPath: "EINK",
  });
  assert.equal(userA.active, true);
  assert.equal(userA.hideHeader, true);
  assert.equal(userA.hideSidebar, true);
  assert.equal(userA.removePadding, true);
  assert.equal(userA.wakeLock, true);

  const userB = evaluateKioskState(profiles, {
    userId: "user-b",
    isAdmin: false,
    dashboardPath: "eink",
  });
  assert.equal(userB.active, false);
});

test("CSS builders generate styles when active and empty string when inactive", () => {
  const inactive = evaluateKioskState([], {});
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
  assert.match(buildMainStyles(full), /--mdc-drawer-width:\s*0px/);
  assert.match(buildDrawerStyles(full), /\.mdc-drawer\s*\{/);
  assert.match(buildLovelaceStyles(full), /--header-height:\s*0px/);
  assert.match(buildViewStyles(full), /padding:\s*0px/);
  assert.match(buildNotificationStyles(full), /ha-toast/);
});
