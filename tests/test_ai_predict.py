"""Tests du Sprint 3 : /predict, mapping des classes, classifieurs (mock, ONNX, GroundingDINO)."""
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
AI_SERVICE = ROOT / "ai-service"
sys.path.insert(0, str(AI_SERVICE))

import labels  # noqa: E402
import main as ai_api  # noqa: E402
from config import canonicalize_label  # noqa: E402
from classifiers import (  # noqa: E402
    GroundingDinoClassifier,
    MockClassifier,
    ModelClassifier,
    ModelUnavailableError,
    QwenVisionClassifier,
    build_classifier,
)

try:
    import numpy  # noqa: F401
    import onnx  # noqa: F401
    import onnxruntime  # noqa: F401
    HAS_ONNX = True
except ImportError:
    HAS_ONNX = False


def png(color=(30, 120, 220), size=(64, 64)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color=color).save(buffer, format="PNG")
    return buffer.getvalue()


def solid(color) -> Image.Image:
    return Image.new("RGB", (64, 64), color=color)


class LabelsMappingTests(unittest.TestCase):
    def test_known_class_maps_to_card_slug(self):
        self.assertEqual(labels.slug_for("plastic bottle"), "bouteille-plastique")
        self.assertEqual(labels.slug_for("battery"), "pile")

    def test_matching_ignores_case_dashes_and_underscores(self):
        self.assertEqual(labels.slug_for("Plastic-Bottle"), "bouteille-plastique")
        self.assertEqual(labels.slug_for("  PLASTIC_bottle "), "bouteille-plastique")

    def test_unknown_ignored_and_empty_classes_return_none(self):
        self.assertIsNone(labels.slug_for("spaceship"))
        self.assertIsNone(labels.slug_for("unrecognized object"))  # liste "ignore"
        self.assertIsNone(labels.slug_for(""))
        self.assertIsNone(labels.slug_for(None))

    def test_every_slug_of_the_mapping_exists_in_the_seed(self):
        seed = (ROOT / "db" / "seed.sql").read_text(encoding="utf-8")
        for label in labels.known_labels():
            slug = labels.slug_for(label)
            self.assertIn(f"('{slug}'", seed, f"{label} pointe vers un slug absent du seed : {slug}")

    def test_the_eight_classes_of_the_team_detector_are_mapped(self):
        from config import DEFAULT_WASTE_CATEGORIES

        for category in DEFAULT_WASTE_CATEGORIES:
            self.assertIsNotNone(labels.slug_for(category), category)

    def test_grounding_dino_composite_synonyms_resolve_to_one_category(self):
        label = "plastic bottle plastic drinks bottle"
        canonical = canonicalize_label(label)
        self.assertEqual(canonical, "plastic bottle")
        self.assertEqual(labels.slug_for(canonical), "bouteille-plastique")

    def test_cigarette_synonyms_map_to_the_butt_card(self):
        for label in ("cigarette filter", "cigarette stub", "cigarette"):
            canonical = canonicalize_label(label)
            self.assertEqual(canonical, "cigarette butt")
            self.assertEqual(labels.slug_for(canonical), "megot")

    def test_composite_labels_from_different_categories_remain_unmapped(self):
        label = "plastic bottle glass bottle"
        self.assertEqual(canonicalize_label(label), label)
        self.assertIsNone(labels.slug_for(label))


class MockClassifierTests(unittest.TestCase):
    mock = MockClassifier()

    def test_is_deterministic(self):
        image = solid((200, 10, 10))
        self.assertEqual(self.mock.predict(image), self.mock.predict(image))

    def test_confidence_is_in_the_plausible_range_without_hint(self):
        for color in [(1, 2, 3), (250, 0, 0), (0, 250, 0), (90, 90, 200)]:
            prediction = self.mock.predict(solid(color))
            self.assertGreaterEqual(prediction.confidence, 0.70)
            self.assertLessEqual(prediction.confidence, 0.98)
            self.assertIsNotNone(labels.slug_for(prediction.label))

    def test_filename_selects_the_class(self):
        prediction = self.mock.predict(solid((1, 1, 1)), hint="megot.jpg")
        self.assertEqual(labels.slug_for(prediction.label), "megot")
        self.assertEqual(prediction.confidence, 0.93)

    def test_filename_match_uses_whole_words(self):
        prediction = self.mock.predict(solid((1, 1, 1)), hint="entire-photo.jpg")
        self.assertNotEqual(prediction.label, "tire")
        self.assertLess(prediction.confidence, 0.99)

    def test_blurry_hint_gives_low_confidence(self):
        prediction = self.mock.predict(solid((1, 1, 1)), hint="photo-flou.jpg")
        self.assertEqual(prediction.confidence, 0.41)

    def test_unknown_hint_gives_unmapped_class(self):
        prediction = self.mock.predict(solid((1, 1, 1)), hint="objet-inconnu.png")
        self.assertIsNone(labels.slug_for(prediction.label))


class FactoryTests(unittest.TestCase):
    def test_defaults_to_qwen_without_model_files(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertIsInstance(build_classifier(ai_api.detector, Path(empty), backend=""), QwenVisionClassifier)

    def test_explicit_model_without_files_uses_team_grounding_dino(self):
        with tempfile.TemporaryDirectory() as empty:
            classifier = build_classifier(ai_api.detector, Path(empty), backend="model")
            self.assertIsInstance(classifier, GroundingDinoClassifier)

    def test_model_file_present_selects_model_classifier(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "waste.onnx").write_bytes(b"x")
            self.assertIsInstance(build_classifier(ai_api.detector, Path(folder), backend="model"), ModelClassifier)

    def test_qwen_remains_default_when_local_model_file_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "waste.onnx").write_bytes(b"x")
            classifier = build_classifier(ai_api.detector, Path(folder), backend="")
            self.assertIsInstance(classifier, QwenVisionClassifier)

    def test_qwen_backend_selects_the_vision_classifier(self):
        self.assertIsInstance(build_classifier(ai_api.detector, backend="qwen"), QwenVisionClassifier)

    def test_mock_backend_can_be_selected_explicitly(self):
        self.assertIsInstance(build_classifier(ai_api.detector, backend="mock"), MockClassifier)

    def test_unknown_backend_is_rejected(self):
        with self.assertRaises(ValueError):
            build_classifier(ai_api.detector, backend="magic")

    def test_default_service_starts_in_qwen_mode(self):
        self.assertEqual(ai_api.classifier.name, "qwen2.5-vl")


class GroundingDinoAdapterTests(unittest.TestCase):
    class FakeDetector:
        ready = False
        model_id = "fake"

        def __init__(self, detections):
            self._detections = detections

        def detect(self, image, categories):
            return self._detections

    def box(self):
        return {"xmin": 0.0, "ymin": 0.0, "xmax": 60.0, "ymax": 60.0}

    def test_top_detection_becomes_the_prediction(self):
        detector = self.FakeDetector([{"label": "aluminum can", "confidence": 0.81, "box": self.box()}])
        prediction = GroundingDinoClassifier(detector).predict(solid((9, 9, 9)))
        self.assertEqual((prediction.label, prediction.confidence), ("aluminum can", 0.81))

    def test_no_detection_gives_unrecognized_zero(self):
        prediction = GroundingDinoClassifier(self.FakeDetector([])).predict(solid((9, 9, 9)))
        self.assertEqual(prediction.confidence, 0.0)
        self.assertIsNone(labels.slug_for(prediction.label))

    def test_tiny_boxes_are_filtered_by_the_team_filters(self):
        tiny = {"xmin": 0.0, "ymin": 0.0, "xmax": 1.0, "ymax": 1.0}
        detector = self.FakeDetector([{"label": "battery", "confidence": 0.9, "box": tiny}])
        self.assertEqual(GroundingDinoClassifier(detector).predict(solid((9, 9, 9))).confidence, 0.0)


class QwenVisionClassifierTests(unittest.TestCase):
    def test_predicts_and_canonicalizes_a_label_from_the_api(self):
        response = io.BytesIO(
            json.dumps(
                {"choices": [{"message": {"content": '{"label":"cigarette","confidence":0.83}'}}]}
            ).encode("utf-8")
        )
        classifier = QwenVisionClassifier(api_url="http://qwen/v1", model="qwen-test", timeout=5)

        with patch("classifiers.qwen.urllib.request.urlopen", return_value=response) as urlopen:
            prediction = classifier.predict(solid((10, 20, 30)))

        self.assertEqual((prediction.label, prediction.confidence), ("cigarette butt", 0.83))
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://qwen/v1/chat/completions")
        self.assertEqual(json.loads(request.data)["model"], "qwen-test")

    def test_rejects_confidence_outside_the_valid_range(self):
        with self.assertRaisesRegex(ValueError, "between 0 and 1"):
            QwenVisionClassifier._parse_prediction(
                '{"label":"plastic bottle","confidence":1.2}',
                labels.known_labels(),
            )

    def test_unavailable_api_is_reported_as_model_unavailable(self):
        classifier = QwenVisionClassifier(api_url="http://qwen/v1", timeout=1)
        with patch(
            "classifiers.qwen.urllib.request.urlopen",
            side_effect=urllib.error.URLError("offline"),
        ):
            with self.assertRaisesRegex(ModelUnavailableError, "Qwen API is unavailable"):
                classifier.predict(solid((10, 20, 30)))


class ModelClassifierErrorTests(unittest.TestCase):
    def test_empty_model_folder_reports_a_clear_error(self):
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(ModelUnavailableError) as ctx:
                ModelClassifier(Path(empty)).predict(solid((1, 1, 1)))
            self.assertIn("README_MODELE", str(ctx.exception))

    def test_missing_class_list_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "waste.onnx").write_bytes(b"x")
            with self.assertRaises(ModelUnavailableError) as ctx:
                ModelClassifier(Path(folder)).predict(solid((1, 1, 1)))
            self.assertIn("classes", str(ctx.exception))

    def test_corrupted_file_does_not_leak_a_stack_trace(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "waste.onnx").write_bytes(b"pas un modele")
            (Path(folder) / "labels.txt").write_text("a\nb\n")
            with self.assertRaises(ModelUnavailableError):
                ModelClassifier(Path(folder)).predict(solid((1, 1, 1)))

    def test_missing_dependency_is_reported_for_keras(self):
        try:
            import tensorflow  # noqa: F401
            self.skipTest("TensorFlow installe : le cas d'absence ne peut pas etre teste")
        except ImportError:
            pass
        try:
            import keras  # noqa: F401
            self.skipTest("Keras installe : le cas d'absence ne peut pas etre teste")
        except ImportError:
            pass
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "waste.keras").write_bytes(b"x")
            (Path(folder) / "labels.txt").write_text("a\nb\n")
            with self.assertRaises(ModelUnavailableError) as ctx:
                ModelClassifier(Path(folder)).predict(solid((1, 1, 1)))
            self.assertIn("Dependance manquante", str(ctx.exception))

    def test_unsafe_pickle_requires_explicit_opt_in(self):
        try:
            import torch  # noqa: F401
        except ImportError:
            self.skipTest("PyTorch non installe")
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "waste.pt").write_bytes(b"x")
            (Path(folder) / "labels.txt").write_text("a\nb\n")
            with self.assertRaises(ModelUnavailableError):
                ModelClassifier(Path(folder)).predict(solid((1, 1, 1)))


@unittest.skipUnless(HAS_ONNX, "onnx / onnxruntime non installes (pip install -r ai-service/requirements-dev.txt)")
class OnnxLoaderTests(unittest.TestCase):
    """Un vrai petit modele ONNX (moyenne par canal puis couche lineaire) : la classe gagnante suit le canal dominant."""

    @classmethod
    def setUpClass(cls):
        import numpy as np
        import onnx
        from onnx import TensorProto, helper, numpy_helper

        cls.tmp = tempfile.TemporaryDirectory()
        folder = Path(cls.tmp.name)
        weights = numpy_helper.from_array(np.array([[8, 0, 0], [0, 8, 0], [0, 0, 8]], dtype=np.float32), "W")
        nodes = [
            helper.make_node("GlobalAveragePool", ["x"], ["pooled"]),
            helper.make_node("Flatten", ["pooled"], ["flat"], axis=1),
            helper.make_node("Gemm", ["flat", "W"], ["scores"]),
        ]
        graph = helper.make_graph(
            nodes, "tiny",
            [helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 3, 8, 8])],
            [helper.make_tensor_value_info("scores", TensorProto.FLOAT, [1, 3])],
            initializer=[weights],
        )
        model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)])
        model.ir_version = 9
        onnx.save(model, str(folder / "waste.onnx"))
        (folder / "labels.txt").write_text("plastic bottle\nglass bottle\naluminum can\n", encoding="utf-8")
        (folder / "model_config.json").write_text(
            json.dumps({"input_size": [8, 8], "channels_first": True, "normalization": "zero_one", "output": "softmax"}),
            encoding="utf-8",
        )
        cls.folder = folder

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_dominant_channel_selects_the_class(self):
        classifier = ModelClassifier(self.folder)
        red = classifier.predict(solid((255, 0, 0)))
        green = classifier.predict(solid((0, 255, 0)))
        blue = classifier.predict(solid((0, 0, 255)))
        self.assertEqual([red.label, green.label, blue.label], ["plastic bottle", "glass bottle", "aluminum can"])
        self.assertGreater(red.confidence, 0.9)
        self.assertTrue(classifier.ready)
        self.assertEqual(classifier.describe()["format"], "onnx")

    def test_score_count_must_match_declared_classes(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("waste.onnx", "model_config.json"):
                (Path(folder) / name).write_bytes((self.folder / name).read_bytes())
            (Path(folder) / "labels.txt").write_text("une seule\n", encoding="utf-8")
            with self.assertRaises(ModelUnavailableError):
                ModelClassifier(Path(folder)).predict(solid((255, 0, 0)))


class PredictEndpointTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(ai_api.app)
        self.classifier_patch = patch.object(ai_api, "classifier", MockClassifier())
        self.classifier_patch.start()
        self.addCleanup(self.classifier_patch.stop)

    def post(self, name="photo.png", content=None, content_type="image/png"):
        return self.client.post("/predict", files={"file": (name, content if content is not None else png(), content_type)})

    def test_returns_label_confidence_and_slug(self):
        response = self.post("megot.png")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["label"], "cigarette butt")
        self.assertEqual(body["confidence"], 0.93)
        self.assertEqual(body["slug"], "megot")
        self.assertEqual(body["backend"], "mock")

    def test_qwen_result_uses_the_existing_prediction_contract(self):
        response = io.BytesIO(
            json.dumps(
                {"choices": [{"message": {"content": '{"label":"cigarette butt","confidence":0.82}'}}]}
            ).encode("utf-8")
        )
        classifier = QwenVisionClassifier(api_url="http://qwen/v1", timeout=5)
        with patch.object(ai_api, "classifier", classifier), patch(
            "classifiers.qwen.urllib.request.urlopen",
            return_value=response,
        ):
            result = self.post("photo.png")

        self.assertEqual(result.status_code, 200)
        self.assertEqual(
            {key: result.json()[key] for key in ("label", "confidence", "slug", "backend")},
            {
                "label": "cigarette butt",
                "confidence": 0.82,
                "slug": "megot",
                "backend": "qwen2.5-vl",
            },
        )

    def test_unknown_class_has_null_slug(self):
        body = self.post("inconnu.png").json()
        self.assertIsNone(body["slug"])

    def test_low_confidence_is_reported_as_is(self):
        self.assertLess(self.post("flou.png").json()["confidence"], 0.6)

    def test_same_image_gives_same_answer(self):
        self.assertEqual(self.post().json(), self.post().json())

    def test_rejects_a_non_image(self):
        response = self.post("note.png", b"ceci n'est pas une image")
        self.assertEqual(response.status_code, 400)

    def test_rejects_an_unsupported_content_type(self):
        self.assertEqual(self.post("a.gif", png(), "image/gif").status_code, 400)

    def test_missing_file_is_a_422(self):
        self.assertEqual(self.client.post("/predict").status_code, 422)

    def test_oversized_upload_is_a_413(self):
        with patch.object(ai_api, "MAX_UPLOAD_SIZE", 10):
            self.assertEqual(self.post().status_code, 413)

    def test_unavailable_model_is_a_503_with_a_readable_message(self):
        with tempfile.TemporaryDirectory() as empty:
            with patch.object(ai_api, "classifier", ModelClassifier(Path(empty))):
                response = self.post()
        self.assertEqual(response.status_code, 503)
        self.assertIn("Model unavailable", response.json()["detail"])

    def test_inference_crash_does_not_leak_internal_details(self):
        class Boom(MockClassifier):
            def predict(self, image, *, hint=None):
                raise RuntimeError("secret interne /chemin/prive")

        with patch.object(ai_api, "classifier", Boom()):
            response = self.post()
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("secret", response.text)

    def test_health_reports_the_classifier(self):
        health = self.client.get("/health").json()
        self.assertEqual(health["classifier"]["backend"], "mock")
        self.assertTrue(health["classifier"]["ready"])


if __name__ == "__main__":
    unittest.main()
