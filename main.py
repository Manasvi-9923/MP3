"""CLI entry point for the IT Incident Auto-Triage & Tracker."""

import argparse
import json
import logging
from pathlib import Path

from models import IncidentIterator, ReportGenerator, batch_incidents, create_incident
from services import azure_boards, jira, servicenow
from utils.helpers import count_by_team, get_critical_incidents

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "incidents.json"
OUTPUT_DIR = BASE_DIR / "output"


def parse_args():
    parser = argparse.ArgumentParser(description="Auto-triage IT incidents and create tickets.")
    parser.add_argument(
        "--severity",
        choices=["critical", "high", "medium", "low"],
        help="Only push incidents matching the selected severity.",
    )
    parser.add_argument(
        "--data-file",
        default=str(DATA_FILE),
        help="Path to the incident JSON file.",
    )
    parser.add_argument(
        "--batch-size",
        default=3,
        type=int,
        help="Number of incidents to process per batch.",
    )
    return parser.parse_args()


def load_incidents(path):
    with open(path, "r", encoding="utf-8") as file:
        records = json.load(file)
    return [create_incident(record) for record in records]


def push_to_platforms(incident):
    incident.ticket_ids["snow"] = servicenow.create_ticket(incident)
    incident.ticket_ids["jira"] = jira.create_ticket(incident)
    incident.ticket_ids["azure"] = azure_boards.create_ticket(incident)
    return incident


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args()

    incidents = sorted(load_incidents(args.data_file))
    selected_incidents = list(IncidentIterator(incidents, severity=args.severity))

    for batch_number, batch in enumerate(batch_incidents(selected_incidents, args.batch_size), start=1):
        print(f"\nProcessing batch {batch_number} ({len(batch)} incidents)")
        # Generator expression keeps the current batch lazy until each ticket push is requested.
        for incident in (item for item in batch):
            push_to_platforms(incident)

    report = ReportGenerator(selected_incidents, output_dir=OUTPUT_DIR)
    html_path = report.generate_html()
    json_path = report.export_json()

    print("\nRun complete")
    print(f"Processed incidents: {len(selected_incidents)}")
    print(f"Critical incidents: {len(get_critical_incidents(selected_incidents))}")
    print(f"Team counts: {count_by_team(selected_incidents)}")
    print(f"HTML report: {html_path}")
    print(f"JSON summary: {json_path}")


if __name__ == "__main__":
    main()
