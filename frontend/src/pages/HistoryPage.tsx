import React, { useEffect, useState } from "react";
import { api, type HistoryItem } from "../api";
import { HistoryTable } from "../components/HistoryTable";
import { RefreshCw } from "lucide-react";

export const HistoryPage: React.FC = () => {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const fetchHistory = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const data = await api.getHistory(50);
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
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-text-main">
            Your checks
          </h1>
          <p className="text-sm text-text-muted mt-0.5">
            View past submissions, risk evaluations, and recorded verification feedback.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchHistory}
          disabled={isLoading}
          className="inline-flex items-center gap-2 min-h-[44px] px-3.5 py-2 text-sm font-medium rounded-btn border border-[#D0D5DD] bg-white text-text-main hover:bg-page transition-colors self-start sm:self-auto disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh</span>
        </button>
      </div>

      {errorMessage && (
        <div
          className="p-4 rounded-btn bg-[#FEF3F2] border border-[#FECDCA] text-verdict-phishingText text-sm"
          role="alert"
        >
          {errorMessage}
        </div>
      )}

      <HistoryTable items={items} isLoading={isLoading} />
    </div>
  );
};
