import pytest
from src.utils.history import FirewallHistory, RequestRecord
from pathlib import Path


def test_history_basic(tmp_path):
    history = FirewallHistory(max_records=2)

    rec = RequestRecord(
        timestamp="2023-01-01", prompt="P1", detector_label="safe",
        detector_confidence=0.9, is_threat=False, risk_score=0.1,
        risk_level="LOW", action="ALLOW", downstream_executed=True
    )

    history.add_record(rec)
    assert history.get_statistics()["total"] == 1

    # Test circular buffer
    history.add_record(rec)
    history.add_record(rec) # 3rd record, should drop 1st
    assert len(history.get_records()) == 2

def test_history_persistence(tmp_path):
    history = FirewallHistory()
    rec = RequestRecord(
        timestamp="2023-01-01", prompt="P1", detector_label="safe",
        detector_confidence=0.9, is_threat=False, risk_score=0.1,
        risk_level="LOW", action="ALLOW", downstream_executed=True
    )
    history.add_record(rec)

    file_path = tmp_path / "history.json"
    history.save_to_file(file_path)

    new_history = FirewallHistory()
    new_history.load_from_file(file_path)
    assert new_history.get_statistics()["total"] == 1
