"""Jira issue integration."""

import json
from itertools import count

import config
from utils.decorators import log_call, retry

_ticket_counter = count(1)


def _priority_for(severity):
    return {
        "critical": "Highest",
        "high": "High",
        "medium": "Medium",
        "low": "Low",
    }.get(severity, "Low")


@log_call
@retry(times=3)
def create_ticket(incident):
    payload = {
        "fields": {
            "project": {"key": config.JIRA_PROJECT_KEY},
            "summary": incident.title,
            "description": incident.description,
            "issuetype": {"name": "Bug"},
            "priority": {"name": _priority_for(incident.severity)},
            "labels": [incident.incident_type.lower(), incident.severity],
        }
    }
    if config.MOCK_API:
        ticket_id = f"{config.JIRA_PROJECT_KEY}-{next(_ticket_counter)}"
        print(f"[Jira MOCK] {json.dumps(payload)} -> {ticket_id}")
        return ticket_id
    raise RuntimeError("Live Jira calls are not enabled in this training project")

