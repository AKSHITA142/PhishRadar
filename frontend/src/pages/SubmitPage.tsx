import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { InputTabs } from "../components/InputTabs";
import { api, type AnalysisType, type TextKind } from "../api";
import { FileText, ShieldCheck, Sparkles, LockKeyhole, ScanSearch, CircleCheck } from "lucide-react";
import { useThreatTheme } from "../ThreatThemeContext";

export const SubmitPage: React.FC = () => {
  const navigate = useNavigate();
  const { setThreatState } = useThreatTheme();
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleAnalyze = async (payload: {
    type: AnalysisType;
    content: string;
    text_kind?: TextKind;
  }) => {
    setIsLoading(true);
    setErrorMessage(null);

    try {
      const response = await api.analyze(payload);
      setThreatState(response.verdict === "phishing" ? "danger" : response.verdict === "suspicious" ? "suspicious" : "safe");
      // Navigate to Result page passing the response & submitted content via router state
      navigate(`/result/${response.submission_id}`, {
        state: {
          result: response,
          submittedContent: payload.content,
          type: payload.type,
        },
      });
    } catch (err: unknown) {
      if (err instanceof Error) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("An unexpected error occurred during analysis.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-8 sm:space-y-10">
      <section className="landing-hero grid md:grid-cols-[1.25fr_.75fr] items-center gap-8 px-6 py-8 sm:px-10 sm:py-10">
        <div className="relative z-10 space-y-5">
          <span className="eyebrow"><span className="eyebrow-dot" /> Personal threat check</span>
          <div className="space-y-3">
            <h1 className="page-title max-w-2xl text-[2.4rem] sm:text-5xl font-extrabold leading-[1.06]">Pause before you click.<br /><span className="text-brand">Check it with PhishGuard.</span></h1>
            <p className="max-w-xl text-sm sm:text-base text-text-muted leading-relaxed">Spot phishing in a suspicious link, email, text or screenshot. Get a clear risk rating and the signals behind it.</p>
          </div>
          <div className="flex flex-wrap gap-x-5 gap-y-2 text-xs font-semibold text-text-muted">
            <span className="inline-flex items-center gap-2"><CircleCheck className="w-4 h-4 text-brand" /> Clear, explainable results</span>
            <span className="inline-flex items-center gap-2"><LockKeyhole className="w-4 h-4 text-brand" /> Links stay unopened</span>
          </div>
        </div>
        <div className="relative z-10 flex flex-col items-center gap-4 py-3">
          <div className="hero-orbit"><div className="hero-shield"><ShieldCheck className="w-9 h-9" strokeWidth={1.8} /></div></div>
          <div className="quiet-card flex items-center gap-3 px-4 py-3 shadow-sm">
            <div className="icon-tile !w-9 !h-9 !rounded-xl"><ScanSearch className="w-[18px] h-[18px]" /></div>
            <div><p className="text-xs font-bold text-text-main">Private by design</p><p className="text-[11px] text-text-muted mt-0.5">Static analysis. No risky clicks.</p></div>
            <span className="theme-status-dot ml-2 w-2 h-2 rounded-full bg-[#00C458] shadow-[0_0_12px_rgba(0,196,88,.72)]" />
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2 px-1">
          <div><span className="eyebrow">Start a check</span><h2 className="mt-1 text-xl sm:text-2xl font-bold tracking-tight text-text-main">What would you like to inspect?</h2></div>
          <p className="text-xs text-text-muted">Choose a format to get started</p>
        </div>
        <InputTabs onAnalyze={handleAnalyze} isLoading={isLoading} errorMessage={errorMessage} />
      </section>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="quiet-card p-5 space-y-3"><div className="icon-tile"><FileText className="w-5 h-5" /></div><h2 className="text-sm font-bold text-text-main">Understand every verdict</h2><p className="text-xs text-text-muted leading-relaxed">Plain-language warning signs help you decide what to do next with confidence.</p></div>
        <div className="quiet-card p-5 space-y-3"><div className="icon-tile"><ShieldCheck className="w-5 h-5" /></div><h2 className="text-sm font-bold text-text-main">Check more than links</h2><p className="text-xs text-text-muted leading-relaxed">Inspect web addresses, email copy, SMS messages, screenshots and QR codes.</p></div>
        <div className="quiet-card p-5 space-y-3"><div className="icon-tile"><Sparkles className="w-5 h-5" /></div><h2 className="text-sm font-bold text-text-main">Help improve detection</h2><p className="text-xs text-text-muted leading-relaxed">Share whether a result looks right to help improve future defensive analysis.</p></div>
      </section>
    </div>
  );
};
