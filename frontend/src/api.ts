export type AnalysisType = "url" | "text" | "image";
export type TextKind = "email" | "sms";
export type Verdict = "phishing" | "suspicious" | "safe";
export type ImpactLevel = "high" | "medium" | "low";
export type UserFeedbackLabel = "phishing" | "safe";

export interface SignalItem {
  name: string;
  explanation: string;
  impact: ImpactLevel;
  code?: string;
  source?: string;
  direction?: "raises_risk" | "lowers_risk";
  contribution?: number;
  component?: string;
  component_score?: number;
}

export interface AnalyzeRequest {
  type: AnalysisType;
  content: string;
  text_kind?: TextKind;
}

export interface AnalyzeResponse {
  submission_id: number;
  verdict: Verdict;
  risk_score: number;
  signals: SignalItem[];
  advice: string;
}

export interface FeedbackRequest {
  submission_id: number;
  user_label: UserFeedbackLabel;
}

export interface FeedbackResponse {
  ok: boolean;
}

export interface HistoryItem {
  submission_id: number;
  type: string;
  preview: string;
  verdict: Verdict;
  risk_score: number;
  created_at: string;
  feedback: UserFeedbackLabel | null;
}

export interface HealthResponse {
  status: string;
}

const rawBaseUrl = import.meta.env.VITE_API_URL || "";
const normalizedBaseUrl = typeof rawBaseUrl === "string" ? rawBaseUrl.trim().replace(/\/+$/, "") : "";
const BASE_URL = normalizedBaseUrl.replace(/\/api$/i, "");

async function request<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${BASE_URL}${endpoint}`;
  const headers = new Headers(options?.headers);
  if (options?.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  try {
    const response = await fetch(url, { ...options, headers });
    if (!response.ok) {
      let errorMessage = `Server error (${response.status})`;
      try {
        const errorJson = await response.json();
        if (errorJson.detail) {
          errorMessage = errorJson.detail;
        }
      } catch {
        // Fall back to status text
      }
      throw new Error(errorMessage);
    }
    return (await response.json()) as T;
  } catch (err: unknown) {
    if (err instanceof TypeError) {
      throw new Error("Unable to reach the PhishGuard API. Check the API URL and backend connection.");
    }
    if (err instanceof Error) {
      throw err;
    }
    throw new Error("Network connection failed. Please check if the backend is running.");
  }
}

export const api = {
  analyze: (payload: AnalyzeRequest): Promise<AnalyzeResponse> => {
    return request<AnalyzeResponse>("/api/analyze", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  submitFeedback: (payload: FeedbackRequest): Promise<FeedbackResponse> => {
    return request<FeedbackResponse>("/api/feedback", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getHistory: (limit = 100, offset = 0): Promise<HistoryItem[]> => {
    return request<HistoryItem[]>(`/api/history?limit=${limit}&offset=${offset}`, {
      method: "GET",
    });
  },

  checkHealth: (): Promise<HealthResponse> => {
    return request<HealthResponse>("/api/health", {
      method: "GET",
    });
  },
};
