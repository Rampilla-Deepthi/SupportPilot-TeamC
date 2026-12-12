
import joblib
import os

# Model configuration
MODEL_PATH = "models/telecom_classifier_augmented.pkl"
CONFIDENCE_THRESHOLD = 70.0


class TelecomClassifier:

    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Trained model not found: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)

    def classify_complaint(self, complaint):

        # Validate input
        if not isinstance(complaint, str) or not complaint.strip():
            return {
                "success": False,
                "error": "Please enter a valid complaint."
            }

        complaint = complaint.strip()

        # Predict category
        probabilities = self.model.predict_proba([complaint])[0]

        predicted_index = probabilities.argmax()
        predicted_category = self.model.classes_[predicted_index]

        confidence = float(probabilities[predicted_index] * 100)

        # Human review decision
        if confidence >= CONFIDENCE_THRESHOLD:
            status = "Automatically Classified"
            requires_human_review = False
        else:
            status = "Human Review Required"
            requires_human_review = True

        # Return result
        return {
            "success": True,
            "complaint": complaint,
            "category": predicted_category,
            "confidence": round(confidence, 2),
            "status": status,
            "requires_human_review": requires_human_review
        }


# Create a reusable classifier instance
classifier = TelecomClassifier()


def classify_complaint(complaint):
    return classifier.classify_complaint(complaint)

