
from agents.diagnosis_agent import diagnosis_agent
from agents.retrieval_agent import retrieval_agent
from agents.resolution_agent import resolution_agent
from agents.validation_agent import validation_agent
from agents.escalation_agent import escalation_agent


class SupportPilotOrchestrator:

    def run(self, complaint):

        # Step 1: Diagnosis Agent
        diagnosis = diagnosis_agent.run(complaint)

        if not diagnosis.get("success"):
            return {
                "success": False,
                "failed_agent": "Diagnosis Agent",
                "error": diagnosis.get("error")
            }

        # Step 2: Retrieval Agent
        retrieval = retrieval_agent.run(
            complaint,
            diagnosis["category"]
        )

        if not retrieval.get("success"):
            return {
                "success": False,
                "failed_agent": "Retrieval Agent",
                "error": retrieval.get("error")
            }

        # Step 3: Resolution Agent
        resolution = resolution_agent.run(
            complaint,
            retrieval["retrieved_articles"]
        )

        if not resolution.get("success"):
            return {
                "success": False,
                "failed_agent": "Resolution Agent",
                "error": resolution.get("error")
            }

        # Step 4: Validation Agent
        validation = validation_agent.run(
            diagnosis,
            retrieval,
            resolution
        )

        if not validation.get("success"):
            return {
                "success": False,
                "failed_agent": "Validation Agent",
                "error": validation.get("error")
            }

        # Step 5: Escalation Agent
        escalation = escalation_agent.run(validation)

        if not escalation.get("success"):
            return {
                "success": False,
                "failed_agent": "Escalation Agent",
                "error": escalation.get("error")
            }

        # Return complete workflow result
        return {
            "success": True,
            "agent": "SupportPilot Orchestrator",
            "diagnosis": diagnosis,
            "retrieval": retrieval,
            "resolution": resolution,
            "validation": validation,
            "escalation": escalation,
            "final_decision": escalation["decision"]
        }


# Create a reusable Orchestrator
supportpilot_orchestrator = SupportPilotOrchestrator()
