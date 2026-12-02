import { useEffect, useState } from "react";
import {
  applyThemePreference,
  getResolvedTheme,
  getStoredThemePreference,
} from "../utils/theme";

export function useTheme() {
  const [preference, setPreference] = useState(() => getStoredThemePreference());
  const [resolvedTheme, setResolvedTheme] = useState(() =>
    getResolvedTheme(getStoredThemePreference())
  );

  useEffect(() => {
    applyThemePreference(preference);
    setResolvedTheme(getResolvedTheme(preference));
  }, [preference]);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const handleSystemChange = () => {
      if (preference === "system") {
        setResolvedTheme(getResolvedTheme("system"));
      }
    };
    const handleStorage = (e) => {
      if (e.key === "color-scheme") {
        const next = getStoredThemePreference();
        setPreference(next);
        setResolvedTheme(getResolvedTheme(next));
      }
    };
    mq.addEventListener("change", handleSystemChange);
    window.addEventListener("storage", handleStorage);
    return () => {
      mq.removeEventListener("change", handleSystemChange);
      window.removeEventListener("storage", handleStorage);
    };
  }, [preference]);

  const toggleTwoState = () => {
    const systemIsDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const target = resolvedTheme === "dark" ? "light" : "dark";
    const targetMatchesSystem =
      (target === "dark" && systemIsDark) || (target === "light" && !systemIsDark);
    setPreference(targetMatchesSystem ? "system" : target);
  };

  return {
    preference,
    resolvedTheme,
    setPreference,
    toggleTwoState,
  };
}
