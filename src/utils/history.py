"""Request history and logging for AIShield.

Tracks all firewall decisions for analytics and auditing.
"""

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class RequestRecord:
    """Record of a single firewall request."""

    timestamp: str
    prompt: str
    detector_label: str
    detector_confidence: float
    is_threat: bool
    risk_score: float
    risk_level: str
    action: str
    downstream_executed: bool
    processing_time_ms: Optional[float] = None
    source: str = "direct"  # direct, indirect, document


class FirewallHistory:
    """Manages request history and provides analytics."""

    def __init__(self, max_records: int = 1000):
        """Initialize history manager.

        Parameters
        ----------
        max_records : int
            Maximum number of records to keep in memory (default: 1000)
        """
        self.max_records = max_records
        self._records: List[RequestRecord] = []

    def add_record(self, record: RequestRecord) -> None:
        """Add a new record to history.

        Parameters
        ----------
        record : RequestRecord
            The request record to add
        """
        self._records.append(record)

        # Keep only the most recent records
        if len(self._records) > self.max_records:
            self._records = self._records[-self.max_records :]

    def get_records(
        self,
        limit: Optional[int] = None,
        action: Optional[str] = None,
        risk_level: Optional[str] = None,
    ) -> List[RequestRecord]:
        """Retrieve records from history with optional filtering.

        Parameters
        ----------
        limit : int, optional
            Maximum number of records to return (most recent first)
        action : str, optional
            Filter by action (ALLOW, REVIEW, BLOCK)
        risk_level : str, optional
            Filter by risk level (LOW, MEDIUM, HIGH)

        Returns
        -------
        List[RequestRecord]
            Filtered list of records
        """
        records = list(reversed(self._records))

        if action is not None:
            records = [r for r in records if r.action == action]

        if risk_level is not None:
            records = [r for r in records if r.risk_level == risk_level]

        if limit is not None:
            records = records[:limit]

        return records

    def get_statistics(self) -> Dict[str, Any]:
        """Calculate statistics from history.

        Returns
        -------
        Dict[str, Any]
            Statistics including counts by action, risk level, threat status
        """
        if not self._records:
            return {
                "total": 0,
                "by_action": {},
                "by_risk_level": {},
                "threats": 0,
                "safe": 0,
                "avg_processing_time_ms": 0.0,
            }

        by_action = {"ALLOW": 0, "REVIEW": 0, "BLOCK": 0}
        by_risk_level = {"LOW": 0, "MEDIUM": 0, "HIGH": 0}
        threats = 0
        safe = 0
        processing_times = []

        for record in self._records:
            by_action[record.action] = by_action.get(record.action, 0) + 1
            by_risk_level[record.risk_level] = by_risk_level.get(record.risk_level, 0) + 1

            if record.is_threat:
                threats += 1
            else:
                safe += 1

            if record.processing_time_ms is not None:
                processing_times.append(record.processing_time_ms)

        avg_time = sum(processing_times) / len(processing_times) if processing_times else 0.0

        return {
            "total": len(self._records),
            "by_action": by_action,
            "by_risk_level": by_risk_level,
            "threats": threats,
            "safe": safe,
            "avg_processing_time_ms": round(avg_time, 2),
            "block_rate": (by_action["BLOCK"] + by_action["REVIEW"]) / len(self._records)
            if self._records
            else 0.0,
        }

    def save_to_file(self, filepath: Path) -> None:
        """Save history to JSON file.

        Parameters
        ----------
        filepath : Path
            Path to save the history file
        """
        filepath.parent.mkdir(parents=True, exist_ok=True)

        records_data = [asdict(record) for record in self._records]

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(records_data, f, indent=2, ensure_ascii=False)

    def load_from_file(self, filepath: Path) -> None:
        """Load history from JSON file.

        Parameters
        ----------
        filepath : Path
            Path to load the history file from
        """
        if not filepath.is_file():
            return

        with open(filepath, "r", encoding="utf-8") as f:
            records_data = json.load(f)

        self._records = [RequestRecord(**record) for record in records_data]

        # Apply max_records limit
        if len(self._records) > self.max_records:
            self._records = self._records[-self.max_records :]

    def clear(self) -> None:
        """Clear all records from history."""
        self._records.clear()
