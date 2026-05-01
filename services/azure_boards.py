"""Azure Boards work item integration."""

import json
from itertools import count

import config
from utils.decorators import log_call, retry

_ticket_counter = count(config.AZURE_BOARDS_MOCK_START_ID)


def _priority_for(severity):
    return {"critical": 1, "high": 2, "medium": 3, "low": 4}.get(severity, 4)


@log_call
@retry(times=3)
def create_ticket(incident):
    payload = [
        {"op": "add", "path": "/fields/System.Title", "value": incident.title},
        {
            "op": "add",
            "path": "/fields/Microsoft.VSTS.Common.Priority",
            "value": _priority_for(incident.severity),
        },
        {"op": "add", "path": "/fields/System.AssignedTo", "value": incident.assigned_team},
    ]
    if config.MOCK_API:
        ticket_id = next(_ticket_counter)
        print(f"[Azure Boards MOCK] {json.dumps(payload)} -> {ticket_id}")
        return ticket_id
    raise RuntimeError("Live Azure Boards calls are not enabled in this training project")
