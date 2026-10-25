import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Header } from "./components/Header";
import { SubmitPage } from "./pages/SubmitPage";
import { ResultPage } from "./pages/ResultPage";
import { HistoryPage } from "./pages/HistoryPage";
import { HowItWorksPage } from "./pages/HowItWorksPage";

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col bg-page">
        {/* Shared Header (64px height) */}
        <Header />

        {/* Main Content Area (Max width 880px, centered) */}
        <main className="flex-1 max-w-content w-full mx-auto px-4 py-8 sm:py-10">
          <Routes>
            <Route path="/" element={<SubmitPage />} />
            <Route path="/result/:id" element={<ResultPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/how-it-works" element={<HowItWorksPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="border-t border-border bg-card py-6 mt-auto">
          <div className="max-w-content mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-text-muted">
            <p>PhishGuard Defensive Threat Analysis System &copy; {new Date().getFullYear()}</p>
            <p>Untrusted links are never opened or executed on user hardware.</p>
          </div>
        </footer>
      </div>
    </BrowserRouter>
  );
};

export default App;
