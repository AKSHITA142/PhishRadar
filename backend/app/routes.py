from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from .db import get_db, Submission, Feedback
from .schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    FeedbackRequest,
    FeedbackResponse,
    HistoryItem,
    HealthResponse,
)
from .services.analyzer import analyze_submission
from .services.rate_limit import check_rate_limit
from .services.validation import validate_analyze_request

router = APIRouter(prefix="/api", tags=["PhishGuard"])


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze a URL, message text, or screenshot",
)
def analyze(
    request: Request,
    payload: AnalyzeRequest,
    db: Session = Depends(get_db),
):
    # Enforce rate limit per client IP
    check_rate_limit(request)

    # Validate input content
    validate_analyze_request(payload)

    # Orchestrate analysis and DB storage
    response = analyze_submission(payload, db)
    return response


@router.post(
    "/feedback",
    response_model=FeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit user feedback on a verdict",
)
def submit_feedback(
    payload: FeedbackRequest,
    db: Session = Depends(get_db),
):
    submission = db.query(Submission).filter(Submission.id == payload.submission_id).first()
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Submission with ID {payload.submission_id} does not exist.",
        )

    feedback_record = Feedback(
        submission_id=payload.submission_id,
        user_label=payload.user_label,
    )
    db.add(feedback_record)
    db.commit()

    return FeedbackResponse(ok=True)


@router.get(
    "/history",
    response_model=List[HistoryItem],
    status_code=status.HTTP_200_OK,
    summary="List recent submissions and user feedback",
)
def get_history(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    submissions = (
        db.query(Submission)
        .order_by(desc(Submission.created_at))
        .offset(offset)
        .limit(limit)
        .all()
    )

    items: List[HistoryItem] = []
    for sub in submissions:
        # Find latest feedback if available
        latest_feedback: Optional[str] = None
        if sub.feedback_entries:
            latest_feedback = sub.feedback_entries[-1].user_label

        items.append(
            HistoryItem(
                submission_id=sub.id,
                type=sub.type,
                preview=sub.content_preview,
                verdict=sub.verdict,
                risk_score=sub.risk_score,
                created_at=sub.created_at.isoformat(),
                feedback=latest_feedback,
            )
        )

    return items


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check probe",
)
def health_check():
    return HealthResponse(status="ok")
