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
              <p className="text-sm text-text-muted leading-relaxed">
                {signal.explanation}
              </p>
            </div>
            <div className="shrink-0">
              <span
                className={`inline-block px-2.5 py-0.5 text-xs font-bold uppercase rounded border ${style.bg} ${style.text} ${style.border}`}
                data-impact={impact}
                title={`Risk Impact: ${impact}`}
              >
                {impact}
              </span>
            </div>
          </div>
        );
      })}
    </div>
  );
};
