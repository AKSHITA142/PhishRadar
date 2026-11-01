import React from "react";
import { Link } from "react-router-dom";
import { Shield, EyeOff, Cpu, RotateCcw, SearchCheck } from "lucide-react";

export const HowItWorksPage: React.FC = () => {
  return (
    <div className="space-y-8 sm:space-y-10">
      <div className="space-y-3 max-w-3xl">
        <span className="eyebrow"><SearchCheck className="w-3.5 h-3.5" /> Inside the analysis</span>
        <h1 className="page-title text-3xl sm:text-5xl font-extrabold">
          A clearer way to spot phishing.
        </h1>
        <p className="text-base text-text-muted leading-relaxed max-w-2xl">
          PhishGuard looks for patterns commonly found in deceptive messages and links, then turns those signals into a result you can act on.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="quiet-card p-6 sm:p-7 space-y-4">
          <div className="icon-tile">
            <EyeOff className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            1. Zero Execution Isolation
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            We never visit, download, or execute submitted links and files in the runtime process. All analyses are performed statically on structure, grammar, pretexts, and brand similarities.
          </p>
        </div>

        <div className="quiet-card p-6 sm:p-7 space-y-4">
          <div className="icon-tile">
            <Cpu className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            2. Multi-Signal Threat Scoring
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Submissions are decomposed into specific signals—such as character substitution, coercive deadlines, credential harvesting keywords, and disposable top-level domains.
          </p>
        </div>

        <div className="quiet-card p-6 sm:p-7 space-y-4">
          <div className="icon-tile">
            <Shield className="w-5 h-5 text-brand" />
          </div>
          <h2 className="text-base font-bold text-text-main">
            3. Strict Verdict Thresholds
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            Scores range from 0 to 100. To reduce disruptive false alarms, only scores 70 and above trigger a full <strong>Phishing</strong> warning. 40–69 triggers <strong>Suspicious</strong>, and 0–39 indicates <strong>Safe</strong>.
          </p>
        </div>

        <div className="quiet-card p-6 sm:p-7 space-y-4">
          <div className="icon-tile">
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

      <div className="landing-hero p-7 sm:p-10 text-center space-y-3">
        <h2 className="text-lg font-bold text-text-main">
          Ready to verify a suspicious item?
        </h2>
        <p className="text-sm text-text-muted max-w-md mx-auto">
          Test any link, email copy, SMS, or QR screenshot now to see our detection signals in action.
        </p>
        <div>
          <Link
            to="/"
            className="button-primary inline-flex items-center min-h-[46px] px-5 py-2.5 text-white text-sm font-bold rounded-xl transition-colors"
          >
            Start analysis
          </Link>
        </div>
      </div>
    </div>
  );
};
