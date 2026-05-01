"""Incident domain model and subclasses."""

from datetime import datetime
import re

from utils.classifier import detect_severity, detect_type

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
REQUIRED_FIELDS = {"id", "title", "description", "reported_by", "timestamp", "assigned_team"}


class Incident:
    def __init__(self, id, title, description, reported_by, timestamp, assigned_team):
        self.id = id
        self.title = title
        self.description = description
        self.reported_by = reported_by
        self.timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        self.assigned_team = assigned_team
        self._severity = None
        self.ticket_ids = {}
        self.incident_type = self.__class__.__name__

    def classify(self):
        raise NotImplementedError("Subclasses must implement classify()")

    @property
    def severity(self):
        return self._severity

    @property
    def combined_text(self):
        return f"{self.title} {self.description}"

    @staticmethod
    def validate_schema(record):
        missing = REQUIRED_FIELDS - set(record)
        if missing:
            raise ValueError(f"Incident record missing fields: {', '.join(sorted(missing))}")
        if not isinstance(record["id"], str) or not record["id"].strip():
            raise ValueError("Incident id must be a non-empty string")
        datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00"))
        return True

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "reported_by": self.reported_by,
            "timestamp": self.timestamp.isoformat(),
            "assigned_team": self.assigned_team,
            "type": self.incident_type,
            "severity": self.severity,
            "ticket_ids": self.ticket_ids,
        }

    def __str__(self):
        return f"{self.id} | {self.incident_type} | {self.severity} | {self.title}"

    def __repr__(self):
        return (
            f"{self.__class__.__name__}(id={self.id!r}, severity={self.severity!r}, "
            f"assigned_team={self.assigned_team!r})"
        )

    def __lt__(self, other):
        return SEVERITY_ORDER.get(self.severity, 99) < SEVERITY_ORDER.get(other.severity, 99)


class NetworkIncident(Incident):
    def __init__(self, *args, affected_host=None, protocol=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.affected_host = affected_host
        self.protocol = protocol

    def classify(self):
        text = self.combined_text
        host_match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b|[\w-]+(?:-db-\d+|\.corp)?", text)
        protocol_match = re.search(r"\b(TCP|UDP|ICMP|DNS)\b", text, re.IGNORECASE)
        self.affected_host = host_match.group(0) if host_match else "unknown"
        self.protocol = protocol_match.group(1).upper() if protocol_match else "unknown"
        self._severity = detect_severity(text)
        return self

    def escalate(self):
        return f"Paging on-call network team for {self.id}"

    def to_dict(self):
        data = super().to_dict()
        data.update({"affected_host": self.affected_host, "protocol": self.protocol})
        return data


class AppIncident(Incident):
    def __init__(self, *args, app_name=None, error_code=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.app_name = app_name
        self.error_code = error_code

    def classify(self):
        text = self.combined_text
        app_match = re.search(r"\b([A-Z][A-Za-z]+|checkout|payment|API|job)\b", self.title, re.IGNORECASE)
        code_match = re.search(r"\b(?:HTTP[- ]?)?(\d{3}|[A-Za-z]+Exception)\b", text, re.IGNORECASE)
        self.app_name = app_match.group(1) if app_match else "application"
        self.error_code = code_match.group(0) if code_match else "unknown"
        self._severity = detect_severity(text)
        return self

    def get_stack_trace(self):
        return f"{self.id}: simulated stack trace snippet for {self.app_name}"

    def to_dict(self):
        data = super().to_dict()
        data.update({"app_name": self.app_name, "error_code": self.error_code})
        return data


class SecurityIncident(Incident):
    def __init__(self, *args, threat_type=None, source_ip=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.threat_type = threat_type
        self.source_ip = source_ip

    def classify(self):
        text = self.combined_text
        threat_match = re.search(
            r"\b(breach|ransomware|brute[- ]force|malware|phishing|unauthorized|suspicious login|firewall rule)\b",
            text,
            re.IGNORECASE,
        )
        ip_match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)
        self.threat_type = threat_match.group(1).lower() if threat_match else "unknown"
        self.source_ip = ip_match.group(0) if ip_match else "unknown"
        self._severity = detect_severity(text)
        return self

    def notify_soc(self):
        return f"SOC notified for {self.id}: {self.threat_type}"

    def to_dict(self):
        data = super().to_dict()
        data.update({"threat_type": self.threat_type, "source_ip": self.source_ip})
        return data


class IncidentIterator:
    def __init__(self, incidents, severity=None):
        self.incidents = [i for i in incidents if severity is None or i.severity == severity]
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.incidents):
            raise StopIteration
        incident = self.incidents[self.index]
        self.index += 1
        return incident


def create_incident(record):
    Incident.validate_schema(record)
    detected = detect_type(f"{record['title']} {record['description']}")
    incident_classes = {
        "network": NetworkIncident,
        "security": SecurityIncident,
        "app": AppIncident,
        "general": AppIncident,
    }
    return incident_classes[detected](**record).classify()


def batch_incidents(incidents, batch_size=3):
    """Yield incidents in batches of batch_size."""
    for index in range(0, len(incidents), batch_size):
        yield incidents[index : index + batch_size]

