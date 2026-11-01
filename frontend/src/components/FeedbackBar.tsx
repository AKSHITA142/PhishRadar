import React, { useState } from "react";
import { api, type UserFeedbackLabel } from "../api";
import { Check } from "lucide-react";

interface FeedbackBarProps {
  submissionId: number;
  initialFeedback?: UserFeedbackLabel | null;
}

export const FeedbackBar: React.FC<FeedbackBarProps> = ({
  submissionId,
  initialFeedback = null,
}) => {
  const [feedback, setFeedback] = useState<UserFeedbackLabel | null>(initialFeedback);
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleFeedback = async (label: UserFeedbackLabel) => {
    if (feedback || submitting) return;
    setSubmitting(true);
    setErrorMessage(null);

    try {
      await api.submitFeedback({
        submission_id: submissionId,
        user_label: label,
      });
      setFeedback(label);
    } catch (err: unknown) {
      if (err instanceof Error) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Failed to record feedback.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="bg-card border border-border rounded-card p-5">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-semibold text-text-main">
            Was this result right?
          </h3>
          <p className="text-xs text-text-muted mt-0.5">
            Your confirmation trains future iterations of our detection models.
          </p>
        </div>

        {feedback ? (
        <div className="feedback-confirmation flex items-center gap-2 text-sm font-medium text-[#FF7588] bg-[#2C1018] border border-[#642131] px-3.5 py-2 rounded-btn">
            <Check className="w-4 h-4 text-brand" />
            <span>Thank you for your feedback! Recorded as {feedback}.</span>
          </div>
        ) : (
          <div className="flex items-center gap-2.5 w-full sm:w-auto">
            <button
              type="button"
              disabled={submitting}
              onClick={() => handleFeedback("phishing")}
              className="flex-1 sm:flex-none min-h-[44px] px-4 py-2 text-sm font-medium rounded-btn border border-border bg-card text-text-main hover:bg-[#211018] transition-colors disabled:opacity-50"
            >
              {submitting ? "Saving..." : "Yes, it is phishing"}
            </button>
            <button
              type="button"
              disabled={submitting}
              onClick={() => handleFeedback("safe")}
              className="flex-1 sm:flex-none min-h-[44px] px-4 py-2 text-sm font-medium rounded-btn border border-border bg-card text-text-main hover:bg-[#211018] transition-colors disabled:opacity-50"
            >
              {submitting ? "Saving..." : "No, it looks safe"}
            </button>
          </div>
        )}
      </div>

      {errorMessage && (
        <p className="text-xs text-verdict-phishingText mt-2" role="alert">
          {errorMessage}
        </p>
      )}
    </div>
  );
};
