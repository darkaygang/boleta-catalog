import copy
import json
import unittest
import uuid
from server.analytics import record, report, validate_event, estimate, add_visitor, digest


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.state = {"products": [{"id": "P1", "title": "Lentes"}], "leads": [], "stats": {"events": {}, "daily": {}, "totals": 0}}
        self.visitor, self.session = str(uuid.uuid4()), str(uuid.uuid4())
        self.page = {"event": "page_view", "visitor_id": self.visitor, "session_id": self.session, "source": "instagram", "device": "mobile"}

    def put(self, data, stamp="2026-12-02T12:00:00+00:00"):
        record(self.state, data, stamp, "private-test-secret")

    def test_validation_excludes_pii_and_unbounded_properties(self):
        allowed = {"page_view", "active_time"}
        self.assertTrue(validate_event(self.page, allowed))
        for extra in ({"name": "x"}, {"source": []}, {"device": {}}, {"event": []}, {"session_id": "email@example.com"}, {"active_seconds": True}, {"active_seconds": 14401}, {"url": "https://private.invalid"}):
            self.assertFalse(validate_event({**self.page, **extra}, allowed), extra)
        self.assertFalse(validate_event({"event": "active_time"}, allowed))

    def test_repeat_page_is_deduplicated_and_visitors_are_estimates(self):
        self.put(self.page)
        self.put(self.page)
        self.put({**self.page, "session_id": str(uuid.uuid4())})
        result = report(self.state, "2026-12")["monthly"]
        self.assertEqual(result["sessions"], 2)
        self.assertEqual(result["page_views"], 2)
        self.assertEqual(result["unique_visitors_estimate"], 1)
        self.assertEqual(result["sources"], {"instagram": 2})
        self.assertEqual(result["devices"], {"mobile": 2})

    def test_time_is_cumulative_deduplicated_and_wall_clock_limited(self):
        self.put(self.page)
        data = {"event": "active_time", "session_id": self.session, "active_seconds": 30}
        self.put(data, "2026-12-02T12:00:30+00:00")
        self.put(data, "2026-12-02T12:00:31+00:00")
        self.put({**data, "active_seconds": 5000}, "2026-12-02T12:01:00+00:00")
        result = report(self.state, "2026-12")["monthly"]
        self.assertEqual(result["active_seconds"], 62)
        self.assertEqual(result["avg_active_seconds"], 62)
        self.assertNotIn("active_time", self.state["stats"]["events"])

    def test_venezuela_month_boundary_credits_original_visit(self):
        self.put(self.page, "2026-12-01T03:59:30+00:00")
        self.put({"event": "active_time", "session_id": self.session, "active_seconds": 60}, "2026-12-01T04:00:30+00:00")
        result = report(self.state, "2026-11")["monthly"]
        self.assertEqual(result["active_seconds"], 60)
        self.assertEqual(result["daily"]["2026-11-30"]["visits"], 1)

    def test_persistence_and_report_never_contain_raw_identifiers(self):
        self.put(self.page)
        for result in (self.state, report(self.state, "2026-12")):
            raw = json.dumps(result)
            self.assertNotIn(self.visitor, raw)
            self.assertNotIn(self.session, raw)
        public = report(self.state, "2026-12")
        self.assertNotIn("active_sessions", public)
        self.assertNotIn("visitors", public["monthly"])

    def test_products_are_real_bounded_and_history_is_not_invented(self):
        self.put({"event": "view_product", "product_id": "P1"})
        self.put({"event": "add_to_selection", "product_id": "P1"})
        self.put({"event": "view_product", "product_id": "unknown"})
        self.assertEqual(report(self.state, "2026-12")["monthly"]["products"], [{"id": "P1", "title": "Lentes", "views": 1, "adds": 1}])
        self.assertEqual(report(self.state, "2025-01")["monthly"]["sessions"], 0)

    def test_visitor_estimator_is_fixed_size_and_reasonable(self):
        registers = [0] * 1024
        for i in range(5000):
            add_visitor(registers, digest("secret", str(i)))
        self.assertLess(abs(estimate(registers) - 5000), 600)
        self.assertEqual(len(registers), 1024)

    def test_sessions_expire_and_months_are_bounded(self):
        self.put(self.page)
        self.put({**self.page, "session_id": str(uuid.uuid4())}, "2026-12-03T12:00:00+00:00")
        self.assertEqual(len(self.state["stats"]["active_sessions"]), 1)
        row = copy.deepcopy(self.state["stats"]["monthly"]["2026-12"])
        self.state["stats"]["monthly"].update({f"2025-{i:02}": copy.deepcopy(row) for i in range(1, 13)})
        self.put({"event": "open_cart"})
        self.assertLessEqual(len(self.state["stats"]["monthly"]), 13)

    def test_live_session_keeps_time_after_two_hours_and_existing_products_keep_counts(self):
        self.put(self.page)
        active = {"event": "active_time", "session_id": self.session, "active_seconds": 3600}
        self.put(active, "2026-12-02T13:00:00+00:00")
        self.put({**active, "active_seconds": 7300}, "2026-12-02T14:01:40+00:00")
        self.assertEqual(report(self.state, "2026-12")["monthly"]["active_seconds"], 7300)
        row = self.state["stats"]["monthly"]["2026-12"]
        row["products"] = {str(i): {"views": 0, "adds": 0} for i in range(499)}
        row["products"]["P1"] = {"views": 1, "adds": 0}
        self.put({"event": "view_product", "product_id": "P1"}, "2026-12-02T14:02:00+00:00")
        self.assertEqual(row["products"]["P1"]["views"], 2)

