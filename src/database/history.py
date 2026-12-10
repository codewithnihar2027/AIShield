from sqlalchemy import select

from src.database.connection import session_scope
from src.database.models import (
    AuditLog, DetectionResult, LLMResponse, PolicyDecisionRecord,
    PromptRequest, RiskAssessment,
)
from src.utils.history import RequestRecord


def _save_response(db, request_id, result, model_name):
    if not model_name or not (result.downstream_response or result.downstream_error):
        return
    row = db.scalar(select(LLMResponse).where(LLMResponse.request_id == request_id))
    if row is None:
        row = LLMResponse(request_id=request_id)
        db.add(row)
    row.model_name = model_name
    row.response_text = result.downstream_response
    row.error = result.downstream_error
    row.response_ms = result.llm_ms


class DatabaseHistory:
    """Every query here is limited to one user."""

    def __init__(self, user_id: int):
        self.user_id = user_id

    def save(self, result, source="direct", model_name=None) -> int:
        with session_scope() as db:
            request = PromptRequest(user_id=self.user_id, prompt_text=result.prompt, source=source)
            db.add(request)
            db.flush()
            db.add_all([
                DetectionResult(
                    request_id=request.id, model_name="tfidf-logreg",
                    label=result.detector_label, confidence=result.detector_confidence,
                    processing_ms=result.detection_ms),
                RiskAssessment(request_id=request.id, score=result.risk_score, level=result.risk_level),
                PolicyDecisionRecord(
                    request_id=request.id, action=result.action,
                    executed=result.downstream_executed),
                AuditLog(user_id=self.user_id, action=f"request_{result.action.lower()}",
                         details={"request_id": request.id}),
            ])
            _save_response(db, request.id, result, model_name)
            return request.id

    def save_approval(self, request_id, result, model_name) -> None:
        with session_scope() as db:
            policy = db.scalar(
                select(PolicyDecisionRecord)
                .join(PromptRequest, PromptRequest.id == PolicyDecisionRecord.request_id)
                .where(PromptRequest.id == request_id, PromptRequest.user_id == self.user_id))
            if policy is None:
                raise PermissionError("Request not found for this user")
            policy.human_approved = True
            policy.executed = result.downstream_executed
            _save_response(db, request_id, result, model_name)
            db.add(AuditLog(user_id=self.user_id, action="request_approved",
                            details={"request_id": request_id}))

    def get_records(self, limit=None):
        query = (
            select(PromptRequest, DetectionResult, RiskAssessment, PolicyDecisionRecord)
            .join(DetectionResult, DetectionResult.request_id == PromptRequest.id)
            .join(RiskAssessment, RiskAssessment.request_id == PromptRequest.id)
            .join(PolicyDecisionRecord, PolicyDecisionRecord.request_id == PromptRequest.id)
            .where(PromptRequest.user_id == self.user_id)
            .order_by(PromptRequest.id.desc())
            .limit(limit)
        )
        with session_scope() as db:
            return [
                RequestRecord(
                    timestamp=req.created_at.astimezone().strftime("%Y-%m-%d %H:%M:%S"),
                    prompt=req.prompt_text or "",
                    detector_label=det.label, detector_confidence=det.confidence,
                    is_threat=det.label != "safe", risk_score=risk.score,
                    risk_level=risk.level, action=policy.action,
                    downstream_executed=policy.executed,
                    processing_time_ms=det.processing_ms,
                )
                for req, det, risk, policy in db.execute(query)
            ]

    def get_statistics(self):
        records = self.get_records()
        total = len(records)
        threats = sum(r.is_threat for r in records)
        by_action, by_risk = {}, {}
        for r in records:
            by_action[r.action] = by_action.get(r.action, 0) + 1
            by_risk[r.risk_level] = by_risk.get(r.risk_level, 0) + 1
        return {
            "total": total, "threats": threats, "safe": total - threats,
            "block_rate": by_action.get("BLOCK", 0) / total if total else 0,
            "by_action": by_action, "by_risk_level": by_risk,
        }