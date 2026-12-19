from classifier import classify_complaint


class DiagnosisAgent:

    def run(self, complaint):

        # Use the existing telecom classifier
        result = classify_complaint(complaint)

        # Handle invalid complaints or classification errors
        if not result.get("success"):
            return result

        # Prepare the Diagnosis Agent output
        return {
            "success": True,
            "agent": "Diagnosis Agent",
            "complaint": result["complaint"],
            "category": result["category"],
            "diagnosis_confidence": result["confidence"],
            "status": result["status"],
            "requires_human_review": result["requires_human_review"]
        }


# Create a reusable Diagnosis Agent
diagnosis_agent = DiagnosisAgent()