import React from "react";
import { Link } from "react-router-dom";
import { Shield, EyeOff, Cpu, RotateCcw } from "lucide-react";

export const HowItWorksPage: React.FC = () => {
  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-text-main">
          How PhishGuard Protects You
        </h1>
        <p className="text-base text-text-muted leading-relaxed">
          PhishGuard analyzes suspicious digital communications using a defensive heuristic pipeline without executing harmful code.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="bg-card border border-border rounded-card p-6 space-y-3">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand">
            <EyeOff className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            1. Zero Execution Isolation
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            We never visit, download, or execute submitted links and files in the runtime process. All analyses are performed statically on structure, grammar, pretexts, and brand similarities.
          </p>
        </div>

        <div className="bg-card border border-border rounded-card p-6 space-y-3">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand">
            <Cpu className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            2. Multi-Signal Threat Scoring
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Submissions are decomposed into specific signals—such as character substitution, coercive deadlines, credential harvesting keywords, and disposable top-level domains.
          </p>
        </div>

        <div className="bg-card border border-border rounded-card p-6 space-y-3">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand">
            <Shield className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            3. Strict Verdict Thresholds
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Scores range from 0 to 100. To reduce disruptive false alarms, only scores 70 and above trigger a full <strong>Phishing</strong> warning. 40–69 triggers <strong>Suspicious</strong>, and 0–39 indicates <strong>Safe</strong>.
          </p>
        </div>

        <div className="bg-card border border-border rounded-card p-6 space-y-3">
          <div className="w-10 h-10 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand">
            <RotateCcw className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            4. Closed-Loop Model Learning
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            User verification votes are securely saved to our database without storing full submitted content, creating an active dataset for scheduled offline model retraining.
          </p>
        </div>
      </div>

      <div className="bg-card border border-border rounded-card p-6 text-center space-y-3">
        <h2 className="text-lg font-bold text-text-main">
          Ready to verify a suspicious item?
        </h2>
        <p className="text-sm text-text-muted max-w-md mx-auto">
          Test any link, email copy, SMS, or QR screenshot now to see our detection signals in action.
        </p>
        <div>
          <Link
            to="/"
            className="inline-flex items-center min-h-[44px] px-5 py-2.5 bg-brand text-white text-sm font-semibold rounded-btn hover:bg-brand-hover transition-colors"
          >
            Start analysis
          </Link>
        </div>
      </div>
    </div>
  );
};
