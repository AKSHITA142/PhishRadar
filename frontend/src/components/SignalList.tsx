import React from "react";
import type { SignalItem, ImpactLevel } from "../api";

interface SignalListProps {
  signals: SignalItem[];
}

const impactStyles: Record<ImpactLevel, { bg: string; text: string; border: string }> = {
  high: {
    bg: "bg-[#350810]",
    text: "text-[#FF334E]",
    border: "border-[#761729]",
  },
  medium: {
    bg: "bg-[#2C1018]",
    text: "text-[#FF7588]",
    border: "border-[#642131]",
  },
  low: {
    bg: "bg-[#202027]",
    text: "text-[#C4C2CA]",
    border: "border-[#38353E]",
  },
};

export const SignalList: React.FC<SignalListProps> = ({ signals }) => {
  if (!signals || signals.length === 0) {
    return (
      <p className="text-sm text-text-muted py-2">
        No specific threat signals were identified for this submission.
      </p>
    );
  }

  return (
    <div className="divide-y divide-border" role="list">
      {signals.map((signal, index) => {
        const impact = (signal.impact || "low").toLowerCase() as ImpactLevel;
        const style = impactStyles[impact] || impactStyles.low;
        const lowersRisk = signal.direction === "lowers_risk";
        const sourceLabel: Record<string, string> = {
          email_model: "Email model",
          url_model: "URL model",
          embedded_url_model: "Embedded URL model",
          sms_model: "SMS model",
          sms_policy: "SMS policy",
        };

        return (
          <div
            key={index}
            className="py-3.5 first:pt-0 last:pb-0 flex flex-col sm:flex-row sm:items-start justify-between gap-3"
            role="listitem"
          >
            <div className="space-y-1 pr-2">
              <h4 className="text-sm font-semibold text-text-main">
                {signal.name}
              </h4>
              {signal.source && (
                <p className="text-[11px] font-semibold uppercase tracking-wide text-text-muted">
                  {signal.component && `${signal.component} · `}
                  {sourceLabel[signal.source] || signal.source.replaceAll("_", " ")}
                  {signal.direction && ` · ${lowersRisk ? "lowered risk" : "raised risk"}`}
                </p>
              )}
              <p className="text-sm text-text-muted leading-relaxed">
                {signal.explanation}
              </p>
            </div>
            <div className="shrink-0">
              <span
                className={`inline-block px-2.5 py-0.5 text-xs font-bold uppercase rounded border ${lowersRisk ? "bg-[#10251D] text-[#72D6A3] border-[#245B41]" : `${style.bg} ${style.text} ${style.border}`}`}
                data-impact={impact}
                title={lowersRisk ? "This evidence lowered the model's phishing score" : `Risk impact: ${impact}`}
              >
                {lowersRisk ? "Reduced risk" : impact}
              </span>
            </div>
          </div>
        );
      })}
    </div>
  );
};
