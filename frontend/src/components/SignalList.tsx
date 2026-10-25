import React from "react";
import type { SignalItem, ImpactLevel } from "../api";

interface SignalListProps {
  signals: SignalItem[];
}

const impactStyles: Record<ImpactLevel, { bg: string; text: string; border: string }> = {
  high: {
    bg: "bg-[#FEE4E2]",
    text: "text-[#B42318]",
    border: "border-[#FECDCA]",
  },
  medium: {
    bg: "bg-[#FEF0C7]",
    text: "text-[#93370D]",
    border: "border-[#FEDF89]",
  },
  low: {
    bg: "bg-[#F2F4F7]",
    text: "text-[#344054]",
    border: "border-[#E4E7EC]",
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
