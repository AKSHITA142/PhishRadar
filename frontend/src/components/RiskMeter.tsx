import React from "react";

interface RiskMeterProps {
  score: number;
}

export const RiskMeter: React.FC<RiskMeterProps> = ({ score }) => {
  // Clamp score between 0 and 100
  const clampedScore = Math.min(Math.max(score, 0), 100);

  return (
    <div className="risk-meter w-full space-y-2.5" aria-label={`Risk meter: ${clampedScore} out of 100`}>
      {/* Risk Meter Track */}
      <div className="relative pt-3 pb-1">
        {/* Score Pointer Marker */}
        <div
          className="absolute top-0 -translate-x-1/2 flex flex-col items-center pointer-events-none transition-all duration-500 ease-out z-10"
          style={{ left: `${clampedScore}%` }}
        >
          <div className="risk-score-marker w-3.5 h-3.5 bg-[#F5F6F8] rotate-45 transform translate-y-1 rounded-sm shadow-sm"></div>
        </div>

        {/* 3-Band Color Bar */}
        <div className="h-3 w-full rounded-full overflow-hidden flex bg-[#252D39] shadow-inner">
          {/* Safe Band: 0 to 39% */}
          <div
            className="risk-safe-band h-full bg-[#686A72]"
            style={{ width: "39%" }}
            title="Safe (0-39)"
          />
          {/* Suspicious Band: 40 to 69% (30% wide) */}
          <div
            className="risk-suspicious-band h-full bg-[#B8324D]"
            style={{ width: "30%" }}
            title="Suspicious (40-69)"
          />
          {/* Phishing Band: 70 to 100% (31% wide) */}
          <div
            className="risk-phishing-band h-full bg-[#FF315B] shadow-[0_0_16px_rgba(255,23,56,.65)]"
            style={{ width: "31%" }}
            title="Phishing (70-100)"
          />
        </div>
      </div>

      {/* Legend & Threshold Labels */}
      <div className="flex justify-between items-center text-xs text-text-muted font-medium pt-0.5">
        <div className="flex items-center gap-1.5">
          <span className="risk-safe-dot w-2 h-2 rounded-full bg-[#686A72]"></span>
          <span>Safe (0–39)</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="risk-suspicious-dot w-2 h-2 rounded-full bg-[#B8324D]"></span>
          <span>Suspicious (40–69)</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="risk-phishing-dot w-2 h-2 rounded-full bg-[#FF315B] shadow-[0_0_8px_rgba(255,23,56,.7)]"></span>
          <span>Phishing (70–100)</span>
        </div>
      </div>
    </div>
  );
};
