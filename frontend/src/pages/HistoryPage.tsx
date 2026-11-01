import React, { useEffect, useState } from "react";
import { api, type HistoryItem } from "../api";
import { HistoryTable } from "../components/HistoryTable";
import { RefreshCw, History, ScanSearch } from "lucide-react";

export const HistoryPage: React.FC = () => {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const fetchHistory = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const data = await api.getHistory(100);
      setItems(data);
    } catch (err: unknown) {
      if (err instanceof Error) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to fetch submission history.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  return (
    <div className="space-y-6 sm:space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="eyebrow"><History className="w-3.5 h-3.5" /> Activity</span>
          <h1 className="page-title text-3xl sm:text-4xl font-extrabold mt-1">
            Analysis history
          </h1>
          <p className="text-sm text-text-muted mt-2 max-w-xl">
            Revisit your recent checks, review risk ratings and see the feedback you shared.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchHistory}
          disabled={isLoading}
          className="inline-flex items-center gap-2 min-h-[44px] px-4 py-2 text-sm font-semibold rounded-xl border border-border bg-card text-text-main hover:bg-[#211018] transition-colors self-start sm:self-auto disabled:opacity-50 shadow-sm"
        >
          <RefreshCw className={`w-4 h-4 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh</span>
        </button>
      </div>

      {errorMessage && (
        <div
          className="p-4 rounded-btn bg-[#25090F] border border-[#761729] text-verdict-phishingText text-sm shadow-[0_0_22px_rgba(255,23,56,.14)]"
          role="alert"
        >
          {errorMessage}
        </div>
      )}

      {!isLoading && !errorMessage && items.length > 0 && <div className="quiet-card inline-flex items-center gap-2 px-3.5 py-2 text-xs text-text-muted"><ScanSearch className="w-4 h-4 text-brand" /> {items.length} {items.length === 1 ? "analysis" : "analyses"} saved</div>}
      <HistoryTable items={items} isLoading={isLoading} />
    </div>
  );
};
