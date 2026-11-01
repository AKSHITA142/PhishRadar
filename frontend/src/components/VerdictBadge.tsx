import React from "react";
import type { Verdict } from "../api";

interface VerdictBadgeProps {
  verdict: Verdict | string;
  size?: "sm" | "md" | "lg";
}

export const VerdictBadge: React.FC<VerdictBadgeProps> = ({ verdict, size = "md" }) => {
  const normalized = (verdict || "").toLowerCase();

  let styles = "bg-[#202027] text-[#C4C2CA] border border-[#38353E]"; // safe default
  let displayLabel = "Safe";

  if (normalized === "phishing") {
    styles = "bg-[#350810] text-[#FF334E] border border-[#761729] shadow-[0_0_18px_rgba(255,23,56,.18)]";
    displayLabel = "Phishing";
  } else if (normalized === "suspicious") {
    styles = "bg-[#2C1018] text-[#FF7588] border border-[#642131]";
    displayLabel = "Suspicious";
  } else {
    styles = "bg-[#202027] text-[#C4C2CA] border border-[#38353E]";
    displayLabel = "Safe";
  }

  const sizeClasses = {
    sm: "px-2.5 py-0.5 text-xs font-semibold",
    md: "px-3 py-1 text-sm font-semibold",
    lg: "px-4 py-1.5 text-base font-bold",
  };

  return (
    <span
      className={`verdict-badge inline-flex items-center justify-center rounded-full tracking-wide uppercase ${styles} ${sizeClasses[size]}`}
      data-verdict={normalized}
      role="status"
    >
      {displayLabel}
    </span>
  );
};
