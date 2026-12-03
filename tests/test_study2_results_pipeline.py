import json
import unittest
from pathlib import Path

from xai_as_closure.session_flatten import (
    ANALYSIS_SCHEMA_VERSION,
    consolidate_session_snapshots,
    flatten_participant_rows,
)


def event(sequence, *, value="study2-app-v17"):
    return {
        "event_sequence": sequence,
        "event_id": f"session:{sequence:06d}",
        "schema_version": "study2-event-v12",
        "application_version": value,
        "material_manifest": {"manifest_sha256": "manifest"},
    }


class ResultsPreparationTests(unittest.TestCase):
    def test_consolidation_keeps_longest_consistent_history(self):
        first = {
            "state": {"archive_id": "archive", "session_id": "session"},
            "events": [event(1)],
            "_source_path": "first.json",
        }
        second = {
            "state": {"archive_id": "archive", "session_id": "session"},
            "events": [event(1), event(2)],
            "_source_path": "second.json",
        }
        kept, conflicts = consolidate_session_snapshots([first, second])
        self.assertEqual(len(kept), 1)
        self.assertEqual(len(kept[0]["events"]), 2)
        self.assertEqual(conflicts, [])

    def test_consolidation_reports_divergent_event_history(self):
        first = {
            "state": {"archive_id": "archive", "session_id": "session"},
            "events": [event(1)],
        }
        second = {
            "state": {"archive_id": "archive", "session_id": "session"},
            "events": [event(1, value="study2-app-other"), event(2)],
        }
        _, conflicts = consolidate_session_snapshots([first, second])
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["event_sequence"], 1)

    def test_participant_export_carries_release_identifiers(self):
        archive = {
            "state": {
                "archive_id": "archive",
                "session_id": "session",
                "participant_id": "participant",
                "prolific_pid": "prolific",
                "condition_id": "P0_A0_F0",
                "schema_version": "study2-state-v10",
                "delivery_spec_version": "anthrokit-hiring-study2-v9",
                "case_set_id": "ai_governance_lead_six_profiles_v8",
                "profile_order": [],
                "trials": {},
            },
            "events": [event(1)],
        }
        row = flatten_participant_rows([archive])[0]
        self.assertEqual(ANALYSIS_SCHEMA_VERSION, "study2-analysis-v3")
        self.assertEqual(row["application_version"], "study2-app-v17")
        self.assertEqual(row["event_schema_version"], "study2-event-v12")
        self.assertEqual(row["material_manifest_sha256"], "manifest")
        self.assertFalse(row["release_identifier_conflict"])

    def test_r_pipeline_preserves_analysis_hierarchy(self):
        root = Path(__file__).resolve().parents[1]
        script = (root / "analysis/archive/interim_analysis_2026-11/run_results_analysis.R").read_text()
        self.assertIn("appropriate_reliance ~ E * A + F", script)
        self.assertIn('p.adjust(', script)
        self.assertIn('method = "holm"', script)
        self.assertIn('"H2_directional_estimate"', script)
        self.assertNotIn("E * A * F +", script)

    def test_example_configuration_matches_current_release(self):
        root = Path(__file__).resolve().parents[1]
        config = json.loads(
            (root / "analysis/archive/interim_analysis_2026-11/results_config.example.json").read_text()
        )
        expected = config["expected_versions"]
        self.assertEqual(expected["analysis_schema_version"], "study2-analysis-v3")
        self.assertEqual(expected["application_version"], "study2-app-v17")
        self.assertEqual(expected["case_set_id"], "ai_governance_lead_six_profiles_v8")


if __name__ == "__main__":
    unittest.main()
