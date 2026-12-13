import re


class TelecomSeverity:
    SEVERITY_TIERS = [
        (
            "Critical",
            "P1",
            [
                "complete outage",
                "total outage",
                "entire network down",
                "no service at all",
                "completely disconnected",
                "all services down",
            ],
        ),
        (
            "High",
            "P2",
            [
                "no internet",
                "internet not working",
                "service unavailable",
                "frequent disconnections",
                "connection keeps disconnecting",
                "keeps disconnecting",
                "unable to connect",
                "network failure",
                "service down",
            ],
        ),
        (
            "Medium",
            "P3",
            [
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
                "recharge failed",
            ],
        ),
    ]

    DEFAULT_SEVERITY = "Low"
    DEFAULT_PRIORITY = "P4"

    def __init__(self, tiers=None):
        raw_tiers = tiers if tiers is not None else self.SEVERITY_TIERS
        self._compiled_tiers = [
            (
                severity,
                priority,
                [self._compile_phrase(phrase) for phrase in phrases],
            )
            for severity, priority, phrases in raw_tiers
        ]

    @staticmethod
    def _normalize_text(complaint: str) -> str:
        lowered = complaint.lower()
        return re.sub(r"\s+", " ", lowered).strip()

    @staticmethod
    def _compile_phrase(phrase: str) -> re.Pattern:
        normalized = re.sub(r"\s+", " ", phrase.strip().lower())
        escaped = re.escape(normalized)
        pattern = rf"(?<!\w){escaped}(?!\w)"
        return re.compile(pattern)

    def analyze_severity(self, complaint: str) -> dict:
        if not isinstance(complaint, str) or not complaint.strip():
            return {
                "severity": self.DEFAULT_SEVERITY,
                "priority": self.DEFAULT_PRIORITY,
            }

        normalized_text = self._normalize_text(complaint)

        for severity, priority, patterns in self._compiled_tiers:
            if any(pattern.search(normalized_text) for pattern in patterns):
                return {
                    "severity": severity,
                    "priority": priority,
                }

        return {
            "severity": self.DEFAULT_SEVERITY,
            "priority": self.DEFAULT_PRIORITY,
        }


severity_analyzer = TelecomSeverity()


def analyze_severity(complaint: str) -> dict:
    return severity_analyzer.analyze_severity(complaint)