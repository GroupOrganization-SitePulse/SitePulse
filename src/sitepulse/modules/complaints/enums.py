from enum import StrEnum


class ComplaintCategory(StrEnum):
    TECHNICAL_ISSUE = "technical_issue"
    FRAUD = "fraud"
    SCAM = "scam"
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    SECURITY_ISSUE = "security_issue"
    OTHER = "other"
