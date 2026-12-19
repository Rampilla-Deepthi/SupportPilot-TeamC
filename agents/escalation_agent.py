
class EscalationAgent:

    CONFIDENCE_THRESHOLD = 70.0

    def run(self, validation_result):

        # Check Validation Agent result
        if not validation_result.get("success"):
            return {
                "success": False,
                "error": "Validation Agent failed."
            }

        final_confidence = float(
            validation_result["final_confidence"]
        )

        if not 0 <= final_confidence <= 100:
            return {
                "success": False,
                "error": "Invalid final confidence score."
            }

        # Escalation decision
        if final_confidence >= self.CONFIDENCE_THRESHOLD:

            return {
                "success": True,
                "agent": "Escalation Agent",
                "final_confidence": final_confidence,
                "decision": "AUTO_RESOLVE",
                "ticket_action": "Resolve ticket",
                "email_required": True,
                "jira_required": False,
                "human_review_required": False,
                "email_sent": False,
                "jira_issue_created": False
            }

        else:

            return {
                "success": True,
                "agent": "Escalation Agent",
                "final_confidence": final_confidence,
                "decision": "ESCALATE",
                "ticket_action": "Send for human review",
                "email_required": False,
                "jira_required": True,
                "human_review_required": True,
                "email_sent": False,
                "jira_issue_created": False
            }


# Create a reusable Escalation Agent
escalation_agent = EscalationAgent()
