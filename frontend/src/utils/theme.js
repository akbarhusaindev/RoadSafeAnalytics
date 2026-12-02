export function getStoredThemePreference() {
  try {
    const val = localStorage.getItem("color-scheme");
    if (val === "light" || val === "dark") return val;
  } catch {
    // ignore storage errors
  }
  return "system";
}

export function getResolvedTheme(pref) {
  if (pref === "light" || pref === "dark") return pref;
  if (typeof window !== "undefined" && window.matchMedia) {
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  return "light";
}

export function applyThemePreference(pref) {
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (pref === "light" || pref === "dark") {
    try {
      localStorage.setItem("color-scheme", pref);
    } catch {
      // ignore
    }
    if (meta) meta.content = pref;
    document.documentElement.dataset.theme = pref;
  } else {
    try {
      localStorage.removeItem("color-scheme");
    } catch {
      // ignore
    }
    if (meta) meta.content = "light dark";
    delete document.documentElement.dataset.theme;
  }
}
