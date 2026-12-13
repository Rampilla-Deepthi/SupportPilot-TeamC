from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).resolve().parent / "models" / "telecom_classifier_augmented.pkl"
CONFIDENCE_THRESHOLD = 70.0


class TelecomClassifier:
    def __init__(self, model_path: Path = MODEL_PATH, confidence_threshold: float = CONFIDENCE_THRESHOLD):
        self.model_path = Path(model_path)
        self.confidence_threshold = float(confidence_threshold)
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Trained model not found at: {self.model_path.resolve()}")
        self.model = joblib.load(self.model_path)

    def _get_classes(self):
        if hasattr(self.model, "classes_"):
            return self.model.classes_
        if hasattr(self.model, "named_steps"):
            final_step = list(self.model.named_steps.values())[-1]
            if hasattr(final_step, "classes_"):
                return final_step.classes_
        raise AttributeError("Loaded model does not expose 'classes_'.")

    def classify_complaint(self, complaint: str) -> dict:
        if not isinstance(complaint, str) or not complaint.strip():
            return {
                "success": False,
                "error": "Please enter a valid complaint."
            }

        cleaned_complaint = complaint.strip()

        try:
            classes = self._get_classes()
            probabilities = self.model.predict_proba([cleaned_complaint])[0]
        except Exception as exc:
            return {
                "success": False,
                "error": f"Classification failed: {exc}"
            }

        predicted_index = int(probabilities.argmax())
        predicted_category = str(classes[predicted_index])
        confidence = float(probabilities[predicted_index] * 100.0)

        requires_human_review = confidence < self.confidence_threshold
        status = "Human Review Required" if requires_human_review else "Automatically Classified"

        return {
            "success": True,
            "complaint": cleaned_complaint,
            "category": predicted_category,
            "confidence": round(confidence, 2),
            "status": status,
            "requires_human_review": requires_human_review,
        }


_default_classifier: TelecomClassifier | None = None


def get_classifier() -> TelecomClassifier:
    global _default_classifier
    if _default_classifier is None:
        _default_classifier = TelecomClassifier()
    return _default_classifier


def classify_complaint(complaint: str) -> dict:
    return get_classifier().classify_complaint(complaint)