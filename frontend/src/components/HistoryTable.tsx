import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import type { HistoryItem } from "../api";
import { VerdictBadge } from "./VerdictBadge";
import { ExternalLink, ShieldAlert, ChevronLeft, ChevronRight } from "lucide-react";

interface HistoryTableProps {
  items: HistoryItem[];
  isLoading: boolean;
}

export const HistoryTable: React.FC<HistoryTableProps> = ({ items, isLoading }) => {
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [pageSize, setPageSize] = useState<number>(10);

  // Reset to page 1 whenever items length changes
  useEffect(() => {
    setCurrentPage(1);
  }, [items.length]);

  if (isLoading) {
    return (
      <div className="soft-card p-12 text-center text-text-muted">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-brand mb-3"></div>
        <p className="text-sm">Loading your checks history...</p>
      </div>
    );
  }

  if (!items || items.length === 0) {
    return (
      <div className="soft-card p-12 text-center">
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

  const totalItems = items.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
  const validPage = Math.min(Math.max(1, currentPage), totalPages);

  const startIndex = (validPage - 1) * pageSize;
  const endIndex = Math.min(startIndex + pageSize, totalItems);
  const paginatedItems = items.slice(startIndex, endIndex);

  const getPageNumbers = (): (number | string)[] => {
    if (totalPages <= 7) {
      return Array.from({ length: totalPages }, (_, i) => i + 1);
    }
    if (validPage <= 4) {
      return [1, 2, 3, 4, 5, "...", totalPages];
    }
    if (validPage >= totalPages - 3) {
      return [1, "...", totalPages - 4, totalPages - 3, totalPages - 2, totalPages - 1, totalPages];
    }
    return [1, "...", validPage - 1, validPage, validPage + 1, "...", totalPages];
  };

  return (
    <div className="bg-card border border-border rounded-card overflow-hidden shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-border bg-[#211018] text-[10px] font-bold text-text-muted uppercase tracking-wider">
              <th className="py-3 px-4">Submitted Preview</th>
              <th className="py-3 px-4">Type</th>
              <th className="py-3 px-4">Verdict</th>
              <th className="py-3 px-4">Risk Score</th>
              <th className="py-3 px-4">Your Feedback</th>
              <th className="py-3 px-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border text-sm">
            {paginatedItems.map((item) => (
              <tr
                key={item.submission_id}
                className="hover:bg-[#211018] transition-colors"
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

      {/* Pagination Footer */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 px-4 py-4 border-t border-border bg-[#0B0408] text-xs">
        {/* Results Counter & Rows Per Page */}
        <div className="flex flex-wrap items-center gap-4 text-text-muted">
          <span>
            Showing <strong className="font-semibold text-text-main">{startIndex + 1}</strong> to{" "}
            <strong className="font-semibold text-text-main">{endIndex}</strong> of{" "}
            <strong className="font-semibold text-text-main">{totalItems}</strong> checks
          </span>

          <div className="flex items-center gap-1.5">
            <span>Per page:</span>
            <select
              value={pageSize}
              onChange={(e) => {
                setPageSize(Number(e.target.value));
                setCurrentPage(1);
              }}
              aria-label="Rows per page"
              className="bg-[#211018] border border-border text-text-main rounded-btn px-2 py-1 text-xs focus:border-brand focus:ring-1 focus:ring-brand outline-none cursor-pointer"
            >
              <option value={5}>5</option>
              <option value={10}>10</option>
              <option value={20}>20</option>
              <option value={50}>50</option>
            </select>
          </div>
        </div>

        {/* Page Navigation Controls */}
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
            disabled={validPage <= 1}
            aria-label="Previous page"
            className="inline-flex items-center gap-1 min-h-[32px] px-2.5 py-1 rounded-btn border border-border bg-[#211018] text-text-main hover:bg-page transition-colors disabled:opacity-40 disabled:cursor-not-allowed shadow-sm"
          >
            <ChevronLeft className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Prev</span>
          </button>

          <div className="flex items-center gap-1">
            {getPageNumbers().map((p, idx) => {
              if (p === "...") {
                return (
                  <span key={`dots-${idx}`} className="px-1.5 py-1 text-text-muted select-none">
                    ...
                  </span>
                );
              }
              const pageNum = p as number;
              const isActive = pageNum === validPage;
              return (
                <button
                  key={pageNum}
                  type="button"
                  onClick={() => setCurrentPage(pageNum)}
                  aria-current={isActive ? "page" : undefined}
                  aria-label={`Page ${pageNum}`}
                  className={`min-w-[32px] h-[32px] px-2 py-1 text-xs rounded-btn transition-colors ${
                    isActive
                      ? "pagination-current bg-[#43C8D8] text-[#031116] shadow-[0_0_16px_rgba(67,200,216,.36)] font-semibold"
                      : "bg-[#211018] border border-border text-text-main hover:bg-page shadow-sm"
                  }`}
                >
                  {pageNum}
                </button>
              );
            })}
          </div>

          <button
            type="button"
            onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
            disabled={validPage >= totalPages}
            aria-label="Next page"
            className="inline-flex items-center gap-1 min-h-[32px] px-2.5 py-1 rounded-btn border border-border bg-[#211018] text-text-main hover:bg-page transition-colors disabled:opacity-40 disabled:cursor-not-allowed shadow-sm"
          >
            <span className="hidden sm:inline">Next</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
};
