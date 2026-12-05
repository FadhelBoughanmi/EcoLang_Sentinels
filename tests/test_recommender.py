import unittest

import pandas as pd

from ecolang.recommender import rank_models


class RankModelsTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame(
            [
                {"SnapshotDate": "2026-01-01", "Model": "A", "API ID": "a", "length": "Short", "Quality": 80, "Carbon": 9, "First AnswerToken (s)": 1},
                {"SnapshotDate": "2026-02-01", "Model": "A", "API ID": "a", "length": "Short", "Quality": 85, "Carbon": 8, "First AnswerToken (s)": 1.5},
                {"SnapshotDate": "2026-02-01", "Model": "B", "API ID": "b", "length": "Short", "Quality": 90, "Carbon": 12, "First AnswerToken (s)": 3},
                {"SnapshotDate": "2026-02-01", "Model": "C", "API ID": "c", "length": "Short", "Quality": 95, "Carbon": 2, "First AnswerToken (s)": 1},
                {"SnapshotDate": "2026-02-01", "Model": "D", "API ID": "d", "length": "Long", "Quality": 99, "Carbon": 1, "First AnswerToken (s)": 1},
            ]
        )

    def test_selects_latest_snapshot_then_applies_constraints_and_ranks_impact(self):
        ranked, reference = rank_models(
            data=self.data,
            benchmark="Quality",
            min_score=85,
            length_column="length",
            length_value="Short",
            max_latency=2,
            impact_column="Carbon",
        )

        self.assertEqual(ranked["Model"].tolist(), ["C", "A"])
        self.assertEqual(reference["Model"], "A")
        self.assertEqual(ranked.iloc[-1]["Quality"], 85)

    def test_returns_no_candidates_when_constraints_are_not_met(self):
        ranked, reference = rank_models(
            data=self.data,
            benchmark="Quality",
            min_score=100,
            length_column="length",
            length_value="Short",
            max_latency=None,
            impact_column="Carbon",
        )

        self.assertTrue(ranked.empty)
        self.assertTrue(reference.empty)

    def test_fails_clearly_when_a_required_column_is_missing(self):
        with self.assertRaisesRegex(ValueError, "Colonnes nécessaires absentes"):
            rank_models(
                data=self.data.drop(columns=["Carbon"]),
                benchmark="Quality",
                min_score=80,
                length_column="length",
                length_value="Short",
                max_latency=None,
                impact_column="Carbon",
            )


if __name__ == "__main__":
    unittest.main()
