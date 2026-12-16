
class ValidationAgent:

    CONFIDENCE_THRESHOLD = 70.0

    def calculate_completeness(self, resolution_result):

        if not resolution_result.get("success"):
            return 0.0

        resolution = resolution_result.get(
            "resolution", ""
        )

        if not isinstance(resolution, str):
            return 0.0

        required_sections = [
            "Complaint Summary:",
            "Recommended Troubleshooting Steps:",
            "Escalation Guidance:",
            "Knowledge Sources:"
        ]

        completed_sections = sum(
            1 for section in required_sections
            if section in resolution
        )

        return round(
            (completed_sections / len(required_sections)) * 100,
            2
        )

    def run(
        self,
        diagnosis_result,
        retrieval_result,
        resolution_result
    ):

        # Check whether previous agents succeeded
        if not diagnosis_result.get("success"):
            return {
                "success": False,
                "error": "Diagnosis Agent failed."
            }

        if not retrieval_result.get("success"):
            return {
                "success": False,
                "error": "Retrieval Agent failed."
            }

        if not resolution_result.get("success"):
            return {
                "success": False,
                "error": "Resolution Agent failed."
            }

        # Get confidence scores
        diagnosis_confidence = float(
            diagnosis_result["diagnosis_confidence"]
        )

        retrieval_score = float(
            retrieval_result["retrieval_score"]
        )

        completeness_score = self.calculate_completeness(
            resolution_result
        )

        # Validate score ranges
        scores = [
            diagnosis_confidence,
            retrieval_score,
            completeness_score
        ]

        if any(score < 0 or score > 100 for score in scores):
            return {
                "success": False,
                "error": "Confidence scores must be between 0 and 100."
            }

        # Slide 10 validation formula
        final_confidence = (
            0.4 * diagnosis_confidence +
            0.4 * retrieval_score +
            0.2 * completeness_score
        )

        final_confidence = round(final_confidence, 2)

        # Determine recommended action
        if final_confidence >= self.CONFIDENCE_THRESHOLD:
            recommended_action = "AUTO_RESOLVE"
            validation_status = "PASSED"
        else:
            recommended_action = "ESCALATE"
            validation_status = "BELOW_THRESHOLD"

        return {
            "success": True,
            "agent": "Validation Agent",
            "diagnosis_confidence": diagnosis_confidence,
            "retrieval_score": retrieval_score,
            "completeness_score": completeness_score,
            "final_confidence": final_confidence,
            "threshold": self.CONFIDENCE_THRESHOLD,
            "validation_status": validation_status,
            "recommended_action": recommended_action
        }


# Create a reusable Validation Agent
validation_agent = ValidationAgent()
