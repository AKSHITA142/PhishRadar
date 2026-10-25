import React, { useMemo } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { ArrowLeft, AlertTriangle } from "lucide-react";
import type { AnalyzeResponse } from "../api";
import { VerdictBadge } from "../components/VerdictBadge";
import { RiskMeter } from "../components/RiskMeter";
import { SignalList } from "../components/SignalList";
import { FeedbackBar } from "../components/FeedbackBar";

export const ResultPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const location = useLocation();

  const stateData = location.state as {
    result?: AnalyzeResponse;
    submittedContent?: string;
    type?: string;
    fromHistory?: boolean;
    submission?: {
      submission_id: number;
      verdict: string;
      risk_score: number;
      preview: string;
      feedback: string | null;
    };
  } | null;

  // Extract result or construct from history entry
  const result: AnalyzeResponse | null = useMemo(() => {
    if (stateData?.result) {
      return stateData.result;
    }
    if (stateData?.submission) {
      const sub = stateData.submission;
      return {
        submission_id: sub.submission_id,
        verdict: sub.verdict as "phishing" | "suspicious" | "safe",
        risk_score: sub.risk_score,
        signals: [
          {
            name: "Archived historical analysis",
            explanation: `Recorded evaluation for preview: ${sub.preview}`,
            impact: sub.verdict === "phishing" ? "high" : sub.verdict === "suspicious" ? "medium" : "low",
          },
        ],
        advice:
          sub.verdict === "phishing"
            ? "Do not open the link or enter any details. If you already did, change that account's password and contact the service through its official app or website."
            : sub.verdict === "suspicious"
            ? "Some signs match phishing. Do not enter personal details. Check with the sender through another channel."
            : "No warning signs found. Still be careful with links or messages you did not expect.",
      };
    }
    return null;
  }, [stateData]);

  const rawContent = stateData?.submittedContent || stateData?.submission?.preview || "";
  const submissionType = stateData?.type || "url";

  // Mark risky parts in URL if keywords appear
  const highlightedUrl = useMemo(() => {
    if (submissionType !== "url" || !rawContent) return null;

    const suspiciousTokens = ["login", "verify", "paypa1", "g00gle", "micros0ft", "secure", "update", "banking", "wallet"];
    let content = rawContent;
    const parts: { text: string; isRisky: boolean }[] = [];

    // Simple tokenizer matching suspicious substrings
    const regex = new RegExp(`(${suspiciousTokens.join("|")})`, "gi");
    let lastIndex = 0;
    let match;

    while ((match = regex.exec(content)) !== null) {
      if (match.index > lastIndex) {
        parts.push({ text: content.slice(lastIndex, match.index), isRisky: false });
      }
      parts.push({ text: match[0], isRisky: true });
      lastIndex = regex.lastIndex;
    }
    if (lastIndex < content.length) {
      parts.push({ text: content.slice(lastIndex), isRisky: false });
    }

    return parts;
  }, [rawContent, submissionType]);

  if (!result) {
    return (
      <div className="bg-card border border-border rounded-card p-10 text-center space-y-4">
        <div className="w-12 h-12 bg-[#FEF3F2] border border-[#FECDCA] text-verdict-phishingText rounded-full flex items-center justify-center mx-auto">
          <AlertTriangle className="w-6 h-6" />
        </div>
        <h2 className="text-lg font-bold text-text-main">Result details unavailable</h2>
        <p className="text-sm text-text-muted max-w-md mx-auto">
          Submission data is not directly loaded in current browser memory. You can inspect all recorded verdicts in your history.
        </p>
        <div className="pt-2">
          <Link
            to="/history"
            className="inline-flex items-center min-h-[44px] px-4 py-2 bg-brand text-white text-sm font-semibold rounded-btn hover:bg-brand-hover transition-colors"
          >
            Go to History
          </Link>
        </div>
      </div>
    );
  }

  const isPhishing = result.verdict === "phishing";

  return (
    <div className="space-y-6">
      {/* Back to Submit */}
      <div>
        <Link
          to="/"
          className="inline-flex items-center gap-2 text-sm font-medium text-text-muted hover:text-text-main transition-colors min-h-[44px]"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Check another link or message</span>
        </Link>
      </div>

      {/* Card 1: Content & Verdict Overview */}
      <div className="bg-card border border-border rounded-card p-6 shadow-sm space-y-6">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-text-muted block mb-1.5">
            Submitted {submissionType}
          </span>
          <div className="p-3.5 bg-page rounded-input border border-border overflow-x-auto">
            {highlightedUrl ? (
              <p className="font-mono text-sm break-all leading-relaxed">
                {highlightedUrl.map((part, idx) =>
                  part.isRisky ? (
                    <mark
                      key={idx}
                      className="bg-[#FEE4E2] text-[#B42318] px-1 py-0.5 rounded font-bold"
                      title="Deceptive / suspicious token flagged"
                    >
                      {part.text}
                    </mark>
                  ) : (
                    <span key={idx}>{part.text}</span>
                  )
                )}
              </p>
            ) : (
              <p className="text-sm text-text-main font-mono whitespace-pre-wrap break-words">
                {rawContent || "Screenshot inspection"}
              </p>
            )}
          </div>
        </div>

        {/* Verdict Badge & Large Score Display */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2 border-t border-border">
          <div className="space-y-1">
            <span className="text-xs text-text-muted uppercase font-medium">Verdict</span>
            <div>
              <VerdictBadge verdict={result.verdict} size="lg" />
            </div>
          </div>

          <div className="text-left sm:text-right">
            <span className="text-xs text-text-muted uppercase font-medium block">Calculated Risk</span>
            <span className="text-2xl sm:text-3xl font-extrabold text-text-main">
              {Math.round(result.risk_score)}{" "}
              <span className="text-base font-normal text-text-muted">/ 100 risk</span>
            </span>
          </div>
        </div>

        {/* 3-Band Risk Meter */}
        <div className="pt-2">
          <RiskMeter score={result.risk_score} />
        </div>
      </div>

      {/* Card 2: Why We Flagged It (Signals) */}
      <div className="bg-card border border-border rounded-card p-6 shadow-sm space-y-4">
        <div>
          <h3 className="text-base font-bold text-text-main">
            Why we flagged it
          </h3>
          <p className="text-xs text-text-muted mt-0.5">
            Heuristic and structural indicators identified during defensibility analysis.
          </p>
        </div>

        <SignalList signals={result.signals} />
      </div>

      {/* Card 3: What To Do Next (Advice) */}
      <div
        className={`rounded-card p-6 border shadow-sm space-y-2 ${
          isPhishing
            ? "bg-[#FEF3F2] border-[#FECDCA] text-[#7A271A]"
            : "bg-card border-border text-text-main"
        }`}
      >
        <h3 className="text-base font-bold">
          What to do next
        </h3>
        <p className="text-sm leading-relaxed">
          {result.advice}
        </p>
      </div>

      {/* Feedback Row */}
      <FeedbackBar
        submissionId={result.submission_id || Number(id)}
        initialFeedback={stateData?.submission?.feedback as "phishing" | "safe" | null}
      />
    </div>
  );
};
