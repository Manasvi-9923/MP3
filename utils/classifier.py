"""Regex-based incident type and severity detection."""

import re

NETWORK_PATTERN = re.compile(
    r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b|\b(?:TCP|UDP|ICMP|VLAN|switch|firewall|DNS|packet loss)\b",
    re.IGNORECASE,
)
SECURITY_PATTERN = re.compile(
    r"\b(?:breach|ransomware|brute[- ]force|malware|phishing|unauthorized|suspicious login|firewall rule)\b",
    re.IGNORECASE,
)
APP_PATTERN = re.compile(
    r"\b(?:error code|[A-Za-z]+Exception|HTTP[- ]?\d{3}|stack trace|API|service|job failed|503|latency)\b",
    re.IGNORECASE,
)

CRITICAL_PATTERN = re.compile(
    r"\b(?:outage|down|breach|ransomware|offline)\b|(?<!non-)\bprod[-\w]*\b|(?<!non-)production\b",
    re.IGNORECASE,
)
HIGH_PATTERN = re.compile(
    r"\b(?:timeout|failing|failed|unavailable|unreachable|suspicious login|503|exception)\b",
    re.IGNORECASE,
)
MEDIUM_PATTERN = re.compile(
    r"\b(?:slow|degraded|warning|intermittent|packet loss|phishing)\b",
    re.IGNORECASE,
)


def normalize_text(text: str) -> str:
    """Collapse whitespace before matching."""
    return re.sub(r"\s+", " ", text or "").strip()


def detect_type(text: str) -> str:
    """Return network, security, app, or general for the supplied text."""
    cleaned = normalize_text(text)
    matches = [
        ("security", SECURITY_PATTERN.search(cleaned)),
        ("network", NETWORK_PATTERN.search(cleaned)),
        ("app", APP_PATTERN.search(cleaned)),
    ]
    for incident_type, match in matches:
        if match:
            return incident_type
    return "general"


def detect_severity(text: str) -> str:
    """Return critical, high, medium, or low for the supplied text."""
    cleaned = normalize_text(text)
    if CRITICAL_PATTERN.search(cleaned):
        return "critical"
    if re.search(r"\b(?:non-production|nonproduction|dev|test)\b", cleaned, re.IGNORECASE):
        return "low"
    if HIGH_PATTERN.search(cleaned):
        return "high"
    if MEDIUM_PATTERN.search(cleaned):
        return "medium"
    return "low"
