# """Detector -> firewall -> LLM."""
# import time

# from __future__ import annotations

# from dataclasses import dataclass, replace
# from typing import Any, Callable, Optional

# from src.detector import PromptDetector
# from src.firewall.firewall import Firewall
# from src.integration.detector_adapter import DetectorAdapter
# from src.llm.ollama_client import OllamaClient, OllamaError


# def mock_llm(prompt: str) -> str:
#     """Stand-in used by tests only."""
#     return f"[Mock LLM] Response for: {prompt}"


# @dataclass(frozen=True)
# class ShieldResult:
#     prompt: str
#     detector_label: str
#     detector_confidence: float
#     is_threat: bool
#     risk_score: float
#     risk_level: str
#     action: str
#     downstream_executed: bool
#     downstream_response: Optional[str] = None
#     downstream_error: Optional[str] = None
#     detection_ms: float = 0.0
#     llm_ms: Optional[float] = None


# class AIShieldPipeline:
#     def __init__(
#         self,
#         detector: PromptDetector | None = None,
#         firewall: Firewall | None = None,
#         downstream: Callable[[str], Any] | None = None,
#     ) -> None:
#         self._detector = detector or PromptDetector()
#         self._firewall = firewall or Firewall()
#         self._downstream = downstream or mock_llm

#     def analyse(self, prompt: str) -> ShieldResult:
#         # If detection fails, this raises and the LLM is never called
#         start = time.perf_counter()
#         detected = DetectorAdapter.adapt(self._detector.predict(prompt))
#         decision = self._firewall.inspect(detected)
#         result = ShieldResult(
#             prompt=prompt,
#             detector_label=decision.label,
#             detector_confidence=decision.confidence,
#             is_threat=detected.is_threat,
#             risk_score=decision.risk_score,
#             risk_level=decision.risk_level,
#             action=decision.action,
#             downstream_executed=False,
#             detection_ms=(time.perf_counter() - start) * 1000,
#         )
#         return self._run(result) if result.action == "ALLOW" else result

#     def approve(self, result: ShieldResult) -> ShieldResult:
#         """Run a held prompt after a human approves it."""
#         if result.action != "REVIEW" or result.downstream_executed:
#             raise PermissionError("Only a pending REVIEW request can be approved")
#         return self._run(result)

#     def _run(self, result: ShieldResult) -> ShieldResult:
#         start = time.perf_counter()
#         try:
#             reply = self._downstream(result.prompt)
#         except OllamaError as exc:
#             return replace(result, downstream_error=str(exc))
#         return replace(result, downstream_executed=True, downstream_response=reply,
#                        downstream_error=None, llm_ms=(time.perf_counter() - start) * 1000)


# def build_shield() -> AIShieldPipeline:
#     """The real application pipeline, using Ollama."""
#     return AIShieldPipeline(downstream=OllamaClient().generate)


"""Detector -> firewall -> LLM."""

from __future__ import annotations

import time
from dataclasses import dataclass, replace
from typing import Any, Callable, Optional

from src.detector import PromptDetector
from src.firewall.firewall import Firewall
from src.integration.detector_adapter import DetectorAdapter
from src.llm.ollama_client import OllamaClient, OllamaError


def mock_llm(prompt: str) -> str:
    """Stand-in used by tests and by inspection-only checks."""
    return f"[Mock LLM] Response for: {prompt}"


@dataclass(frozen=True)
class ShieldResult:
    prompt: str
    detector_label: str
    detector_confidence: float
    is_threat: bool
    risk_score: float
    risk_level: str
    action: str
    downstream_executed: bool
    downstream_response: Optional[str] = None
    downstream_error: Optional[str] = None
    detection_ms: float = 0.0
    llm_ms: Optional[float] = None


class AIShieldPipeline:
    def __init__(
        self,
        detector: PromptDetector | None = None,
        firewall: Firewall | None = None,
        downstream: Callable[[str], Any] | None = None,
    ) -> None:
        self._detector = detector or PromptDetector()
        self._firewall = firewall or Firewall()
        self._downstream = downstream or mock_llm

    def analyse(self, prompt: str) -> ShieldResult:
        start = time.perf_counter()
        # If detection fails, this raises and the LLM is never called
        detected = DetectorAdapter.adapt(self._detector.predict(prompt))
        decision = self._firewall.inspect(detected)
        result = ShieldResult(
            prompt=prompt,
            detector_label=decision.label,
            detector_confidence=decision.confidence,
            is_threat=detected.is_threat,
            risk_score=decision.risk_score,
            risk_level=decision.risk_level,
            action=decision.action,
            downstream_executed=False,
            detection_ms=(time.perf_counter() - start) * 1000,
        )
        return self._run(result) if result.action == "ALLOW" else result

    def approve(self, result: ShieldResult) -> ShieldResult:
        """Run a held prompt after a human approves it."""
        if result.action != "REVIEW" or result.downstream_executed:
            raise PermissionError("Only a pending REVIEW request can be approved")
        return self._run(result)

    def _run(self, result: ShieldResult) -> ShieldResult:
        start = time.perf_counter()
        try:
            reply = self._downstream(result.prompt)
        except OllamaError as exc:
            return replace(result, downstream_error=str(exc))
        return replace(
            result,
            downstream_executed=True,
            downstream_response=reply,
            downstream_error=None,
            llm_ms=(time.perf_counter() - start) * 1000,
        )


def build_shield() -> AIShieldPipeline:
    """The real application pipeline, using Ollama."""
    return AIShieldPipeline(downstream=OllamaClient().generate)