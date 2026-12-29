import unittest
import pandas as pd
from analysis import prepare, select_period, summarize, METRICS

def row(date, state, cases, deaths=0, rate=100):
    return dict(date=date, state=state, newCases=cases, newDeaths=deaths,
                totalCases_per_100k_inhabitants=rate, deaths_per_100k_inhabitants=1)

class AnalysisTests(unittest.TestCase):
    def test_cleaning_and_quality(self):
        original = row("2022-01-01", " sp ", 4)
        raw = pd.DataFrame([original, original, row("bad", "SP", 5),
                            row("2022-01-01", "TOTAL", 5), row("2022-01-03", "SP", -2)])
        df, report = prepare(raw)
        self.assertEqual(len(df), 2)
        self.assertEqual(report["linhas_excluidas"], 2)
        self.assertEqual(report["duplicatas_exatas"], 1)
        self.assertEqual(report["revisoes_negativas"][METRICS["newCases"]], 1)

    def test_conflict_rejected(self):
        with self.assertRaises(ValueError):
            prepare(pd.DataFrame([row("2022-01-01", "SP", 4), row("2022-01-01", "SP", 5)]))

    def test_missing_metric_preserved(self):
        df, _ = prepare(pd.DataFrame([row("2022-01-01", "SP", None)]))
        self.assertTrue(pd.isna(summarize(df, "newCases").iloc[0]["Valor"]))

    def test_date_filter_and_metric_rules(self):
        df, _ = prepare(pd.DataFrame([row("2022-01-02", "SP", 6, rate=120),
                                      row("2022-01-01", "SP", 4, rate=100),
                                      row("2022-01-03", "RJ", 20)]))
        recorte = select_period(df, ["SP"], "2022-01-01", "2022-01-02")
        self.assertEqual(summarize(recorte, "newCases").iloc[0]["Valor"], 10)
        self.assertEqual(summarize(recorte, "totalCases_per_100k_inhabitants").iloc[0]["Valor"], 120)

    def test_schema_validation(self):
        with self.assertRaises(ValueError):
            prepare(pd.DataFrame({"date": ["2022-01-01"]}))

if __name__ == "__main__":
    unittest.main()
