
class TelecomSeverity:

    def analyze_severity(self, complaint):

        if not isinstance(complaint, str) or not complaint.strip():
            return {
                "severity": "Low",
                "priority": "P4"
            }

        text = complaint.lower()

        # Critical severity
        critical_keywords = [
            "complete outage",
            "total outage",
            "entire network down",
            "no service at all",
            "completely disconnected",
            "all services down"
        ]

        # High severity
        high_keywords = [
            "no internet",
            "internet not working",
            "service unavailable",
            "frequent disconnections",
            "connection keeps disconnecting",
            "unable to connect",
            "network failure",
            "service down",
            "keeps disconnecting",
            "connection keeps disconnecting",
        ]

        # Medium severity
        
        medium_keywords = [
            "slow internet",
            "extremely slow",
            "very slow",
            "poor speed",
            "buffering",
            "data limit",
            "data cap",
            "overcharged",
            "incorrect bill",
            "double charged",
            "charged twice",
            "billing issue",
            "recharge failed"
        ]


        if any(keyword in text for keyword in critical_keywords):
            severity = "Critical"
            priority = "P1"

        elif any(keyword in text for keyword in high_keywords):
            severity = "High"
            priority = "P2"

        elif any(keyword in text for keyword in medium_keywords):
            severity = "Medium"
            priority = "P3"

        else:
            severity = "Low"
            priority = "P4"

        return {
            "severity": severity,
            "priority": priority
        }


# Create reusable instance
severity_analyzer = TelecomSeverity()


def analyze_severity(complaint):
    return severity_analyzer.analyze_severity(complaint)
