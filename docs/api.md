# PhishGuard API Contract

## Base URL
The frontend uses same-origin `/api` paths by default. For a separately hosted API, set `VITE_API_URL` to its origin (with or without a trailing `/api`). The Vite development proxy targets `http://127.0.0.1:8000` by default; override it with `VITE_API_URL` or `BACKEND_URL`. Set backend `CORS_ORIGINS` to a comma-separated list of allowed frontend origins only when the frontend calls the API directly.

---

## Endpoints

### 1. Analyze Submission
`POST /api/analyze`

Analyzes an untrusted URL or plain text message (email/SMS). Image payloads return `501 Not Implemented` until OCR and QR decoding are configured; the current backend does not extract image content.

#### Request Body
```json
{
  "type": "url" | "text" | "image",
  "content": "string",
  "text_kind": "email" | "sms"
}
```
- `type`: Required. `"url"`, `"text"`, or `"image"`.
- `content`: Required.
  - For `"url"`: Valid HTTP/HTTPS URL (max 2048 chars).
  - For `"text"`: Raw message body (max 10,000 chars).
  - For `"image"`: Base64 data URL (PNG/JPEG, max 5 MB); currently returns `501`.
- `text_kind`: Optional (only used when `type` is `"text"`). Default: `"email"`.

#### Response `200 OK`
```json
{
  "submission_id": 1,
  "verdict": "phishing",
  "risk_score": 87.0,
  "signals": [
    {
      "code": "url_model:num_subdomains",
      "source": "url_model",
      "direction": "raises_risk",
      "contribution": 0.42,
      "name": "Number of subdomains (observed: 4)",
      "explanation": "This feature increased the phishing score in the trained url model.",
      "impact": "high"
    }
  ],
  "advice": "Do not open the link or enter any details. If you already did, change that account's password and contact the service through its official app or website."
}
```

- `verdict`: `"phishing"` (score 70-100), `"suspicious"` (score 40-69), or `"safe"` (score 0-39).
- `risk_score`: Float between 0.0 and 100.0.
- `signals`: Array of signal objects with `name`, `explanation`, and `impact` (`"high"`, `"medium"`, or `"low"`). Model-backed signals may also include a stable `code`, `source`, `direction` (`"raises_risk"` or `"lowers_risk"`), signed `contribution` to the model's phishing logit, and the input `component` with its `component_score`. Contributions explain model influence; they do not establish intent or causation.
- `advice`: A dynamic evidence summary from the strongest risk-raising/lowering model features, followed by curated safe actions selected by verdict and submission type. It reports model influence, not proof of intent.

---

### 2. Submit Feedback
`POST /api/feedback`

Allows users to confirm or dispute a verdict to assist future model retraining.

#### Request Body
```json
{
  "submission_id": 1,
  "user_label": "phishing" | "safe"
}
```

#### Response `200 OK`
```json
{
  "ok": true
}
```

#### Errors
- `404 Not Found`: If `submission_id` does not exist.

---

### 3. Submission History
`GET /api/history?limit=100&offset=0`

Retrieves past submission previews and user feedback.

#### Query Parameters
- `limit`: Optional integer between 1 and 500 (default: 100).
- `offset`: Optional integer 0 or greater (default: 0).

#### Response `200 OK`
```json
[
  {
    "submission_id": 1,
    "type": "url",
    "preview": "https://paypa1-secure-login.com/verify",
    "verdict": "phishing",
    "risk_score": 87.0,
    "created_at": "2026-10-25T09:20:00Z",
    "feedback": "phishing"
  }
]
```

---

### 4. Health Check
`GET /api/health`

#### Response `200 OK`
```json
{
  "status": "ok"
}
```

---

## Security & Privacy Invariants
1. Submissions are never fetched, opened, crawled, or executed by the backend process.
2. Only the first 200 characters of submitted text or URLs are stored in the database as a preview.
3. Raw uploaded images are never stored in the database.
4. Rate limiting: 30 requests per minute per IP on `/api/analyze`.
