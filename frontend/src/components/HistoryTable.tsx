import React from "react";
import { Link } from "react-router-dom";
import type { HistoryItem } from "../api";
import { VerdictBadge } from "./VerdictBadge";
import { ExternalLink, ShieldAlert } from "lucide-react";

interface HistoryTableProps {
  items: HistoryItem[];
  isLoading: boolean;
}

export const HistoryTable: React.FC<HistoryTableProps> = ({ items, isLoading }) => {
  if (isLoading) {
    return (
      <div className="bg-card border border-border rounded-card p-12 text-center text-text-muted">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-brand mb-3"></div>
        <p className="text-sm">Loading your checks history...</p>
      </div>
    );
  }

  if (!items || items.length === 0) {
    return (
      <div className="bg-card border border-border rounded-card p-12 text-center">
        <div className="w-12 h-12 bg-page border border-border rounded-full flex items-center justify-center mx-auto mb-3 text-text-muted">
          <ShieldAlert className="w-6 h-6 text-brand" />
        </div>
        <h3 className="text-base font-semibold text-text-main mb-1">
          No submissions yet
        </h3>
        <p className="text-sm text-text-muted mb-4 max-w-sm mx-auto">
          Whenever you analyze a URL, message, or screenshot, it will appear here with its threat assessment.
        </p>
        <Link
          to="/"
          className="inline-flex items-center min-h-[44px] px-4 py-2 bg-brand text-white text-sm font-semibold rounded-btn hover:bg-brand-hover transition-colors"
        >
          Check your first link
        </Link>
      </div>
    );
  }

  return (
    <div className="bg-card border border-border rounded-card overflow-hidden shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-border bg-page/40 text-xs font-semibold text-text-muted uppercase tracking-wider">
              <th className="py-3 px-4">Submitted Preview</th>
              <th className="py-3 px-4">Type</th>
              <th className="py-3 px-4">Verdict</th>
              <th className="py-3 px-4">Risk Score</th>
              <th className="py-3 px-4">Your Feedback</th>
              <th className="py-3 px-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border text-sm">
            {items.map((item) => (
              <tr
                key={item.submission_id}
                className="hover:bg-page/50 transition-colors"
              >
                <td className="py-3.5 px-4 font-mono text-xs text-text-main max-w-xs truncate" title={item.preview}>
                  {item.preview || "—"}
                </td>
                <td className="py-3.5 px-4 text-xs font-medium text-text-muted uppercase">
                  {item.type}
                </td>
                <td className="py-3.5 px-4">
                  <VerdictBadge verdict={item.verdict} size="sm" />
                </td>
                <td className="py-3.5 px-4 font-semibold text-text-main">
                  {Math.round(item.risk_score)} / 100
                </td>
                <td className="py-3.5 px-4 text-xs">
                  {item.feedback ? (
                    <span className="font-medium text-brand capitalize">
                      {item.feedback}
                    </span>
                  ) : (
                    <span className="text-text-muted">None</span>
                  )}
                </td>
                <td className="py-3.5 px-4 text-right">
                  <Link
                    to={`/result/${item.submission_id}`}
                    state={{
                      fromHistory: true,
                      submission: {
                        submission_id: item.submission_id,
                        verdict: item.verdict,
                        risk_score: item.risk_score,
                        preview: item.preview,
                        feedback: item.feedback,
                      },
                    }}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-brand hover:underline min-h-[32px] px-2"
                  >
                    <span>View</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
