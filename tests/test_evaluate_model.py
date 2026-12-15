"""Tests de scripts/evaluate_model.py (outil de mesure du modele) avec un predicteur simule."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("evaluate_model", ROOT / "scripts" / "evaluate_model.py")
evaluate_model = importlib.util.module_from_spec(spec)
sys.modules["evaluate_model"] = evaluate_model
spec.loader.exec_module(evaluate_model)


def make_dataset(root: Path, layout: dict[str, int]) -> None:
    for slug, count in layout.items():
        (root / slug).mkdir(parents=True)
        for i in range(count):
            (root / slug / f"{i}.png").write_bytes(b"x")
    (root / "megot" / "notes.txt").write_bytes(b"pas une image")


class CollectSamplesTests(unittest.TestCase):
    def test_one_folder_per_expected_card_and_unknown_folder_expects_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_dataset(Path(tmp), {"megot": 2, "pile": 1, "inconnu": 1})
            samples = evaluate_model.collect_samples(Path(tmp))
        expected = sorted((e or "NONE") for _, e in samples)
        self.assertEqual(expected, ["NONE", "megot", "megot", "pile"])

    def test_non_image_files_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_dataset(Path(tmp), {"megot": 1})
            self.assertEqual(len(evaluate_model.collect_samples(Path(tmp))), 1)


class EvaluateTests(unittest.TestCase):
    def run_eval(self, answers: dict[str, dict], target=0.9):
        """answers : nom de fichier -> reponse de /predict ; l'echantillon est construit pour correspondre."""
        samples = [(Path(name), expected) for name, (expected, _) in answers.items()]
        return evaluate_model.evaluate(samples, lambda p: answers[p.name][1], target)

    def test_accuracy_and_threshold_table(self):
        report = self.run_eval({
            "a.png": ("megot", {"label": "cigarette butt", "confidence": 0.95, "slug": "megot"}),
            "b.png": ("megot", {"label": "cigarette butt", "confidence": 0.80, "slug": "megot"}),
            "c.png": ("pile", {"label": "plastic bag", "confidence": 0.40, "slug": "sac-plastique"}),
            "d.png": ("pile", {"label": "battery", "confidence": 0.65, "slug": "pile"}),
        })
        self.assertEqual(report["images"], 4)
        self.assertAlmostEqual(report["accuracy"], 0.75)
        at = {x["threshold"]: x for x in report["by_threshold"]}
        self.assertEqual(at[0.3]["accepted"], 4)
        self.assertAlmostEqual(at[0.3]["precision"], 0.75)
        self.assertEqual(at[0.5]["accepted"], 3)
        self.assertAlmostEqual(at[0.5]["precision"], 1.0)
        self.assertEqual(at[0.9]["accepted"], 1)

    def test_recommended_threshold_is_the_lowest_reaching_the_target_precision(self):
        report = self.run_eval({
            "a.png": ("megot", {"label": "x", "confidence": 0.95, "slug": "megot"}),
            "b.png": ("pile", {"label": "x", "confidence": 0.40, "slug": "sac-plastique"}),
            "c.png": ("pile", {"label": "x", "confidence": 0.70, "slug": "pile"}),
        })
        self.assertEqual(report["recommended_threshold"], 0.5)

    def test_no_recommendation_when_the_target_is_never_reached(self):
        report = self.run_eval({"a.png": ("megot", {"label": "x", "confidence": 0.99, "slug": "pile"})})
        self.assertIsNone(report["recommended_threshold"])

    def test_unknown_expected_is_correct_only_when_no_card_is_proposed(self):
        report = self.run_eval({
            "ok.png": (None, {"label": "unrecognized object", "confidence": 0.9, "slug": None}),
            "ko.png": (None, {"label": "x", "confidence": 0.9, "slug": "pile"}),
        })
        self.assertAlmostEqual(report["accuracy"], 0.5)
        self.assertEqual(report["confusions"][0], {"expected": "(inconnu)", "predicted": "pile", "count": 1})

    def test_confusions_and_per_card_accuracy(self):
        report = self.run_eval({
            "a.png": ("megot", {"label": "x", "confidence": 0.9, "slug": "chewing-gum"}),
            "b.png": ("megot", {"label": "x", "confidence": 0.9, "slug": "chewing-gum"}),
            "c.png": ("megot", {"label": "x", "confidence": 0.9, "slug": "megot"}),
        })
        self.assertEqual(report["confusions"][0], {"expected": "megot", "predicted": "chewing-gum", "count": 2})
        self.assertAlmostEqual(report["per_card"]["megot"]["accuracy"], 1 / 3)

    def test_a_failing_call_is_counted_not_fatal(self):
        def predict(_):
            raise OSError("service injoignable")

        report = evaluate_model.evaluate([(Path("a.png"), "megot")], predict)
        self.assertEqual((report["images"], report["errors"], report["accuracy"]), (1, 1, 0.0))

    def test_empty_dataset_does_not_divide_by_zero(self):
        report = evaluate_model.evaluate([], lambda p: {})
        self.assertEqual(report["accuracy"], 0.0)

    def test_report_is_readable_and_names_the_variable_to_set(self):
        report = self.run_eval({"a.png": ("megot", {"label": "x", "confidence": 0.95, "slug": "megot"})})
        text = evaluate_model.format_report(report)
        self.assertIn("AI_CONFIDENCE_THRESHOLD=0.3", text)
        self.assertIn("Precision globale", text)


class CommandLineTests(unittest.TestCase):
    def test_missing_folder_returns_an_error_code(self):
        self.assertEqual(evaluate_model.main(["/dossier/qui/nexiste/pas"]), 2)

    def test_empty_folder_returns_an_error_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(evaluate_model.main([tmp]), 2)


if __name__ == "__main__":
    unittest.main()
