import React from "react";
import type { Verdict } from "../api";

interface VerdictBadgeProps {
  verdict: Verdict | string;
  size?: "sm" | "md" | "lg";
}

export const VerdictBadge: React.FC<VerdictBadgeProps> = ({ verdict, size = "md" }) => {
  const normalized = (verdict || "").toLowerCase();

  let styles = "bg-[#D1FADF] text-[#05603A]"; // safe default
  let displayLabel = "Safe";

  if (normalized === "phishing") {
    styles = "bg-[#FEE4E2] text-[#B42318]";
    displayLabel = "Phishing";
  } else if (normalized === "suspicious") {
    styles = "bg-[#FEF0C7] text-[#93370D]";
    displayLabel = "Suspicious";
  } else {
    styles = "bg-[#D1FADF] text-[#05603A]";
    displayLabel = "Safe";
  }

  const sizeClasses = {
    sm: "px-2.5 py-0.5 text-xs font-semibold",
    md: "px-3 py-1 text-sm font-semibold",
    lg: "px-4 py-1.5 text-base font-bold",
  };

  return (
    <span
      className={`inline-flex items-center justify-center rounded-full tracking-wide uppercase ${styles} ${sizeClasses[size]}`}
      role="status"
    >
      {displayLabel}
    </span>
  );
};
