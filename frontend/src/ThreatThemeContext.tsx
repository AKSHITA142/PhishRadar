import React, { createContext, useContext, useLayoutEffect, useState } from "react";
import { useLocation } from "react-router-dom";

export type ThreatState = "default" | "safe" | "suspicious" | "danger";

interface ThreatThemeContextValue {
  threatState: ThreatState;
  setThreatState: (state: ThreatState) => void;
}

const ThreatThemeContext = createContext<ThreatThemeContextValue | null>(null);

const storedThreatState = (): ThreatState => {
  try {
    const stored = window.localStorage.getItem("phishguard-threat-state");
    return stored === "safe" || stored === "suspicious" || stored === "danger" ? stored : "default";
  } catch {
    return "default";
  }
};

export const ThreatThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const location = useLocation();
  const [threatState, setThreatState] = useState<ThreatState>(() =>
    location.pathname === "/" ? "default" : storedThreatState(),
  );

  useLayoutEffect(() => {
    if (location.pathname === "/") {
      setThreatState("default");
    }
  }, [location.pathname]);

  useLayoutEffect(() => {
    document.body.dataset.threatState = threatState;
    try {
      window.localStorage.setItem("phishguard-threat-state", threatState);
    } catch {
      // The theme still applies for this session if storage is unavailable.
    }
  }, [threatState]);

  return (
    <ThreatThemeContext.Provider value={{ threatState, setThreatState }}>
      {children}
    </ThreatThemeContext.Provider>
  );
};

export const useThreatTheme = (): ThreatThemeContextValue => {
  const context = useContext(ThreatThemeContext);
  if (!context) {
    throw new Error("useThreatTheme must be used within ThreatThemeProvider");
  }
  return context;
};
