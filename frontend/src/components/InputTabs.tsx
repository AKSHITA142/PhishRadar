import React, { useState, useRef } from "react";
import { Link2, Mail, MessageSquare, Image as ImageIcon, Upload, X, AlertCircle } from "lucide-react";
import type { AnalysisType, TextKind } from "../api";

interface InputTabsProps {
  onAnalyze: (payload: { type: AnalysisType; content: string; text_kind?: TextKind }) => void;
  isLoading: boolean;
  errorMessage: string | null;
}

type TabKey = "url" | "email" | "sms" | "image";

export const InputTabs: React.FC<InputTabsProps> = ({
  onAnalyze,
  isLoading,
  errorMessage,
}) => {
  const [activeTab, setActiveTab] = useState<TabKey>("url");
  const [urlInput, setUrlInput] = useState("");
  const [emailInput, setEmailInput] = useState("");
  const [smsInput, setSmsInput] = useState("");
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [imageError, setImageError] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const tabs: { key: TabKey; label: string; icon: React.FC<{ className?: string }> }[] = [
    { key: "url", label: "URL", icon: Link2 },
    { key: "email", label: "Email text", icon: Mail },
    { key: "sms", label: "SMS text", icon: MessageSquare },
    { key: "image", label: "Screenshot or QR", icon: ImageIcon },
  ];

  const handleFile = (file: File) => {
    setImageError(null);
    if (!["image/png", "image/jpeg", "image/jpg"].includes(file.type)) {
      setImageError("Please upload a PNG or JPEG image only.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setImageError("Image size must be less than 5 MB.");
      return;
    }

    const reader = new FileReader();
    reader.onload = () => {
      setImagePreview(reader.result as string);
    };
    reader.onerror = () => {
      setImageError("Failed to read image file.");
    };
    reader.readAsDataURL(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading) return;

    if (activeTab === "url") {
      if (!urlInput.trim()) return;
      onAnalyze({ type: "url", content: urlInput.trim() });
    } else if (activeTab === "email") {
      if (!emailInput.trim()) return;
      onAnalyze({ type: "text", content: emailInput.trim(), text_kind: "email" });
    } else if (activeTab === "sms") {
      if (!smsInput.trim()) return;
      onAnalyze({ type: "text", content: smsInput.trim(), text_kind: "sms" });
    } else if (activeTab === "image") {
      if (!imagePreview) {
        setImageError("Please select or drop an image first.");
        return;
      }
      onAnalyze({ type: "image", content: imagePreview });
    }
  };

  return (
    <div className="bg-card border border-border rounded-card p-6 shadow-sm">
      {/* Tab Navigation */}
      <div
        className="flex flex-wrap gap-2 mb-6"
        role="tablist"
        aria-label="Input content types"
      >
        {tabs.map((tab) => {
          const isActive = activeTab === tab.key;
          const Icon = tab.icon;
          return (
            <button
              key={tab.key}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => setActiveTab(tab.key)}
              className={`min-h-[44px] px-4 py-2.5 rounded-btn text-sm font-medium flex items-center gap-2 transition-all ${
                isActive
                  ? "bg-[#101828] text-white shadow-sm"
                  : "bg-white border border-[#D0D5DD] text-[#344054] hover:bg-page"
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Form Content */}
      <form onSubmit={handleSubmit} className="space-y-5">
        {/* URL Input */}
        {activeTab === "url" && (
          <div>
            <label
              htmlFor="url-input"
              className="block text-sm font-semibold text-text-main mb-2"
            >
              Paste the suspicious link
            </label>
            <input
              id="url-input"
              type="url"
              required
              value={urlInput}
              onChange={(e) => setUrlInput(e.target.value)}
              placeholder="https://example-secure-login.com/verify"
              className="w-full min-h-[44px] px-3.5 py-2.5 text-sm font-mono border border-border rounded-input bg-white text-text-main placeholder-text-muted focus:border-brand focus:ring-1 focus:ring-brand"
            />
          </div>
        )}

        {/* Email Input */}
        {activeTab === "email" && (
          <div>
            <label
              htmlFor="email-input"
              className="block text-sm font-semibold text-text-main mb-2"
            >
              Paste the suspicious email text
            </label>
            <textarea
              id="email-input"
              required
              rows={6}
              value={emailInput}
              onChange={(e) => setEmailInput(e.target.value)}
              placeholder="Subject: Urgent action required on your account&#10;&#10;Dear user, we detected an unauthorized login attempt..."
              className="w-full p-3.5 text-sm font-sans border border-border rounded-input bg-white text-text-main placeholder-text-muted focus:border-brand focus:ring-1 focus:ring-brand leading-relaxed"
            />
          </div>
        )}

        {/* SMS Input */}
        {activeTab === "sms" && (
          <div>
            <label
              htmlFor="sms-input"
              className="block text-sm font-semibold text-text-main mb-2"
            >
              Paste the suspicious SMS text
            </label>
            <textarea
              id="sms-input"
              required
              rows={4}
              value={smsInput}
              onChange={(e) => setSmsInput(e.target.value)}
              placeholder="USPS Alert: Package pending verification. Update delivery address at bit.ly/usps-track..."
              className="w-full p-3.5 text-sm font-sans border border-border rounded-input bg-white text-text-main placeholder-text-muted focus:border-brand focus:ring-1 focus:ring-brand leading-relaxed"
            />
          </div>
        )}

        {/* Screenshot / QR Input */}
        {activeTab === "image" && (
          <div className="space-y-3">
            <label className="block text-sm font-semibold text-text-main">
              Upload screenshot or QR code
            </label>
            <div
              onDrop={handleDrop}
              onDragOver={(e) => e.preventDefault()}
              onClick={() => fileInputRef.current?.click()}
              className="border-2 border-dashed border-[#D0D5DD] hover:border-brand rounded-card p-6 text-center cursor-pointer transition-colors bg-page/50"
            >
              <input
                ref={fileInputRef}
                type="file"
                accept="image/png,image/jpeg"
                className="hidden"
                onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
              />

              {imagePreview ? (
                <div className="relative inline-block group">
                  <img
                    src={imagePreview}
                    alt="Uploaded screenshot preview"
                    className="max-h-56 rounded border border-border mx-auto object-contain"
                  />
                  <button
                    type="button"
                    aria-label="Remove uploaded image"
                    onClick={(e) => {
                      e.stopPropagation();
                      setImagePreview(null);
                    }}
                    className="absolute -top-2 -right-2 bg-text-main text-white p-1 rounded-full shadow hover:bg-black transition-colors"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>
              ) : (
                <div className="flex flex-col items-center gap-2 py-4">
                  <div className="w-12 h-12 rounded-full bg-white border border-border flex items-center justify-center text-text-muted">
                    <Upload className="w-6 h-6 text-brand" />
                  </div>
                  <div>
                    <span className="text-sm font-semibold text-brand">
                      Click to upload
                    </span>{" "}
                    <span className="text-sm text-text-muted">or drag and drop</span>
                  </div>
                  <p className="text-xs text-text-muted">
                    PNG or JPEG only (max 5 MB)
                  </p>
                </div>
              )}
            </div>
            {imageError && (
              <p className="text-xs text-verdict-phishingText flex items-center gap-1">
                <AlertCircle className="w-3.5 h-3.5" />
                <span>{imageError}</span>
              </p>
            )}
          </div>
        )}

        {/* Global Error Banner */}
        {errorMessage && (
          <div
            className="p-3.5 rounded-btn bg-[#FEF3F2] border border-[#FECDCA] text-verdict-phishingText text-sm flex items-start gap-2.5"
            role="alert"
          >
            <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
            <span>{errorMessage}</span>
          </div>
        )}

        {/* Bottom Bar: Muted note & Action button */}
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 pt-2 border-t border-border">
          <p className="text-xs text-text-muted">
            We never open the link on your device. Nothing is executed.
          </p>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full sm:w-auto min-h-[44px] px-6 py-2.5 bg-brand hover:bg-brand-hover text-white text-sm font-semibold rounded-btn transition-colors shadow-sm disabled:opacity-60 flex items-center justify-center gap-2"
          >
            {isLoading ? (
              <>
                <svg
                  className="animate-spin -ml-1 mr-2 h-4 w-4 text-white"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  ></circle>
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  ></path>
                </svg>
                <span>Analyzing...</span>
              </>
            ) : (
              <span>Analyze</span>
            )}
          </button>
        </div>
      </form>
    </div>
  );
};
