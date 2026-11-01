from typing import Literal, Optional, List
from pydantic import BaseModel, Field


class SignalItem(BaseModel):
    name: str = Field(..., description="Short title of the detected signal")
    explanation: str = Field(..., description="Plain-language explanation of why this was flagged")
    impact: Literal["high", "medium", "low"] = Field(..., description="Risk impact level")
    code: Optional[str] = Field(None, description="Stable signal or model feature identifier")
    source: Optional[str] = Field(None, description="Model or policy that produced this evidence")
    direction: Optional[Literal["raises_risk", "lowers_risk"]] = Field(None, description="Whether this evidence moved the model toward or away from phishing")
    contribution: Optional[float] = Field(None, description="Signed contribution to the model's phishing logit; present for linear model attributions")
    component: Optional[str] = Field(None, description="Input component that produced this evidence, such as message text or an embedded URL")
    component_score: Optional[float] = Field(None, ge=0.0, le=100.0, description="Risk score for this model component")


class AnalyzeRequest(BaseModel):
    type: Literal["url", "text", "image"] = Field(..., description="Type of content submitted")
    content: str = Field(..., description="The submitted content, URL, text, or base64 image data URL")
    text_kind: Optional[Literal["email", "sms"]] = Field("email", description="Specifier when type is 'text'")


class AnalyzeResponse(BaseModel):
    submission_id: int = Field(..., description="Unique ID of this submission in the database")
    verdict: Literal["phishing", "suspicious", "safe"] = Field(..., description="Consolidated verdict")
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Risk score from 0 to 100")
    signals: List[SignalItem] = Field(default_factory=list, description="List of plain-language signals")
    advice: str = Field(..., description="Plain-language advice on what to do next")


class FeedbackRequest(BaseModel):
    submission_id: int = Field(..., description="ID of the submission being evaluated")
    user_label: Literal["phishing", "safe"] = Field(..., description="User confirmed or disputed label")


class FeedbackResponse(BaseModel):
    ok: bool = True


class HistoryItem(BaseModel):
    submission_id: int
    type: str
    preview: str
    verdict: str
    risk_score: float
    created_at: str
    feedback: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = "ok"


class ErrorDetail(BaseModel):
    detail: str
