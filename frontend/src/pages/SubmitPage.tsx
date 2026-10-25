import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { InputTabs } from "../components/InputTabs";
import { api, type AnalysisType, type TextKind } from "../api";
import { FileText, ShieldCheck, Sparkles } from "lucide-react";

export const SubmitPage: React.FC = () => {
  const navigate = useNavigate();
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
    <div className="space-y-8">
      {/* Hero Header */}
      <div className="text-center space-y-2 pt-2">
        <h1 className="text-3xl sm:text-4xl font-extrabold text-text-main tracking-tight">
          Is it phishing? Check it in seconds.
        </h1>
        <p className="text-base text-text-muted max-w-xl mx-auto leading-relaxed">
          Submit a link, an email, a text message or a screenshot. You get a verdict, a risk score and the reasons behind it.
        </p>
      </div>

      {/* Main Analysis Input Card */}
      <InputTabs
        onAnalyze={handleAnalyze}
        isLoading={isLoading}
        errorMessage={errorMessage}
      />

      {/* 3 Value Proposition Info Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
        <div className="bg-card border border-border rounded-card p-5 space-y-2 shadow-xs">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand mb-1">
            <FileText className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-semibold text-text-main">
            Explained verdicts
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Every analysis comes with plain-language signals and transparent risk impacts so you understand why a verdict was given.
          </p>
        </div>

        <div className="bg-card border border-border rounded-card p-5 space-y-2 shadow-xs">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand mb-1">
            <ShieldCheck className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-semibold text-text-main">
            Four input types
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Inspect suspicious web URLs, email bodies, SMS notifications, or uploaded screenshots containing deceptive text and QR codes.
          </p>
        </div>

        <div className="bg-card border border-border rounded-card p-5 space-y-2 shadow-xs">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand mb-1">
            <Sparkles className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-semibold text-text-main">
            Learns from you
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Confirm or dispute verdicts with one click. Your direct feedback trains and continuously sharpens our defensive detection models.
          </p>
        </div>
      </div>
    </div>
  );
};
