"""ServiceNow incident integration."""

import json
from itertools import count

import config
from utils.decorators import log_call, retry

_ticket_counter = count(1)


def _urgency_for(severity):
    return {"critical": 1, "high": 1, "medium": 2, "low": 3}.get(severity, 3)


@log_call
@retry(times=3)
def create_ticket(incident):
    payload = {
        "short_description": incident.title,
        "description": incident.description,
        "urgency": _urgency_for(incident.severity),
        "category": incident.incident_type.replace("Incident", "").lower(),
        "assignment_group": incident.assigned_team,
    }
    if config.MOCK_API:
        ticket_id = f"MOCK-{config.SERVICENOW_MOCK_PREFIX}-{next(_ticket_counter):03d}"
        print(f"[ServiceNow MOCK] {json.dumps(payload)} -> {ticket_id}")
        return ticket_id
    raise RuntimeError("Live ServiceNow calls are not enabled in this training project")
