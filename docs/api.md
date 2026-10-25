# PhishGuard API Contract

## Base URL
Default: `http://localhost:8000`

---

## Endpoints

### 1. Analyze Submission
`POST /api/analyze`

Analyzes an untrusted URL, plain text message (email/SMS), or image screenshot.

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
  - For `"image"`: Base64 data URL (PNG/JPEG, max 5 MB).
- `text_kind`: Optional (only used when `type` is `"text"`). Default: `"email"`.

#### Response `200 OK`
```json
{
  "submission_id": 1,
  "verdict": "phishing",
  "risk_score": 87.0,
  "signals": [
    {
      "name": "Deceptive keyword in URL",
      "explanation": "The URL contains sensitive credential-targeting words ('login', 'verify').",
      "impact": "high"
    }
  ],
  "advice": "Do not open the link or enter any details. If you already did, change that account's password and contact the service through its official app or website."
}
```

- `verdict`: `"phishing"` (score 70-100), `"suspicious"` (score 40-69), or `"safe"` (score 0-39).
- `risk_score`: Float between 0.0 and 100.0.
- `signals`: Array of signal objects with `name`, `explanation`, and `impact` (`"high"`, `"medium"`, or `"low"`).
- `advice`: Clear plain-language guidance based on the verdict.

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
`GET /api/history?limit=50`

Retrieves past submission previews and user feedback.

#### Query Parameters
- `limit`: Optional integer between 1 and 100 (default: 50).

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
