"""Unit Tests for CFO-OS Agents and Models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from src.models.anomaly_detector import AnomalyDetector
from src.models.cash_flow_forecast import CashFlowForecaster
from src.integrations.zaggle_api import ZaggleAPIClient
from src.integrations.erp_connector import ERPConnector

class TestAnomalyDetector:
    def setup_method(self): self.d = AnomalyDetector()
    def test_score_range(self):
        score = self.d.score({"amount": 25000, "merchant_category": "Travel",
                              "merchant_name": "MakeMyTrip", "timestamp": "2024-03-28T14:00:00"})
        assert 0 <= score <= 100
    def test_high_amount_higher_score(self):
        low  = self.d.score({"amount": 500,    "merchant_category": "Office Supplies",
                             "merchant_name": "Amazon", "timestamp": "2024-03-28T10:00:00"})
        high = self.d.score({"amount": 150000, "merchant_category": "Cash Advance",
                             "merchant_name": "UNKNOWN","timestamp": "2024-03-28T23:00:00"})
        assert high > low
    def test_batch_sorted_descending(self):
        txns = [{"amount": 5000,"merchant_name":"A","merchant_category":"Travel",
                 "timestamp":"2024-03-28T09:00:00"},
                {"amount": 95000,"merchant_name":"B","merchant_category":"Cash Advance",
                 "timestamp":"2024-03-28T22:30:00"}]
        results = self.d.batch_score(txns)
        assert results[0]["anomaly_score"] >= results[1]["anomaly_score"]

class TestCashFlowForecaster:
    def setup_method(self): self.f = CashFlowForecaster()
    def test_correct_periods(self):
        assert len(self.f.predict(periods=13)) == 13
    def test_required_keys(self):
        for w in self.f.predict(periods=4):
            assert {"week","week_start","cash_in","cash_out","net_cash","liquidity_risk"}.issubset(w.keys())
    def test_risk_summary(self):
        s = self.f.get_risk_summary(self.f.predict(13))
        assert s["overall_status"] in ["HEALTHY","HIGH","CRITICAL"]

class TestZaggleAPIClient:
    def setup_method(self): self.c = ZaggleAPIClient()
    def test_demo_transactions(self):
        txns = self.c._demo_transactions(7)
        assert isinstance(txns, list) and len(txns) > 0
    def test_demo_summary_keys(self):
        s = self.c._demo_spend_summary()
        for k in ["total_spend","policy_violations","by_category"]: assert k in s

class TestERPConnector:
    def setup_method(self): self.e = ERPConnector()
    def test_actuals_revenue(self):
        assert self.e._demo_actuals("2024-Q1")["revenue"] > 0
    def test_budget_keys_match_actuals(self):
        a, b = self.e._demo_actuals("2024-Q1"), self.e._demo_budget("2024-Q1")
        for k in a: assert k in b

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
