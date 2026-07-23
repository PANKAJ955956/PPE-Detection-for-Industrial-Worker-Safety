import pytest
from backend.app.services.compliance_service import ComplianceService

def test_evaluate_compliance_safe():
    """
    Test that a worker equipped with all mandatory items is flagged SAFE.
    """
    service = ComplianceService()
    
    # Zone_A rules require helmet and vest
    detections = {
        "persons": [{"track_id": "Worker_1", "bbox": [100, 100, 300, 500]}],
        "ppe": [
            {"class": "helmet", "bbox": [120, 90, 200, 150], "confidence": 0.90},
            {"class": "vest", "bbox": [110, 200, 250, 450], "confidence": 0.95}
        ]
    }
    
    results = service.evaluate_compliance(detections, zone_id="Zone_A")
    
    assert results["status"] == "SAFE"
    assert results["total_count"] == 1
    assert results["safe_count"] == 1
    assert results["compliance_score"] == 100.0
    
    worker = results["workers"][0]
    assert worker["status"] == "SAFE"
    assert len(worker["missing"]) == 0

def test_evaluate_compliance_warning():
    """
    Test that a worker missing exactly one item triggers WARNING.
    """
    service = ComplianceService()
    
    # Missing helmet
    detections = {
        "persons": [{"track_id": "Worker_1", "bbox": [100, 100, 300, 500]}],
        "ppe": [
            {"class": "vest", "bbox": [110, 200, 250, 450], "confidence": 0.95}
        ]
    }
    
    results = service.evaluate_compliance(detections, zone_id="Zone_A")
    
    assert results["status"] == "WARNING"
    worker = results["workers"][0]
    assert worker["status"] == "WARNING"
    assert "helmet" in worker["missing"]

def test_evaluate_compliance_violation():
    """
    Test that a worker missing two or more mandatory items triggers VIOLATION.
    """
    service = ComplianceService()
    
    # Missing helmet and vest
    detections = {
        "persons": [{"track_id": "Worker_1", "bbox": [100, 100, 300, 500]}],
        "ppe": []
    }
    
    results = service.evaluate_compliance(detections, zone_id="Zone_A")
    
    assert results["status"] == "VIOLATION"
    worker = results["workers"][0]
    assert worker["status"] == "VIOLATION"
    assert "helmet" in worker["missing"]
    assert "vest" in worker["missing"]

def test_evaluate_compliance_critical_hazard():
    """
    Test that missing items in restricted Zone B/C escalates to CRITICAL severity.
    """
    service = ComplianceService()
    
    # Zone_C requires helmet, vest, gloves, goggles, boots. Missing all.
    detections = {
        "persons": [{"track_id": "Worker_1", "bbox": [100, 100, 300, 500]}],
        "ppe": []
    }
    
    results = service.evaluate_compliance(detections, zone_id="Zone_C")
    
    assert results["status"] == "CRITICAL"
    worker = results["workers"][0]
    assert worker["status"] == "CRITICAL"
