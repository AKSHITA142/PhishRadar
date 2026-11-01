import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Header } from "./components/Header";
import { SubmitPage } from "./pages/SubmitPage";
import { ResultPage } from "./pages/ResultPage";
import { HistoryPage } from "./pages/HistoryPage";
import { HowItWorksPage } from "./pages/HowItWorksPage";
import { ThreatThemeProvider } from "./ThreatThemeContext";

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <ThreatThemeProvider>
        <div className="app-shell flex flex-col">
          <Header />
          <main className="app-main flex-1">
            <Routes>
              <Route path="/" element={<SubmitPage />} />
              <Route path="/result/:id" element={<ResultPage />} />
              <Route path="/history" element={<HistoryPage />} />
              <Route path="/how-it-works" element={<HowItWorksPage />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>

          {/* Footer */}
          <footer className="app-footer mt-auto">
            <div className="app-footer-inner flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-text-muted">
              <p className="font-semibold text-text-main">PhishGuard <span className="font-normal text-text-muted">© {new Date().getFullYear()}</span></p>
              <p className="inline-flex items-center gap-2"><span className="w-1.5 h-1.5 rounded-full bg-brand" /> Suspicious links are analyzed without opening them.</p>
            </div>
          </footer>
        </div>
      </ThreatThemeProvider>
    </BrowserRouter>
  );
};

export default App;
