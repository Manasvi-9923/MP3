"""Report generation for processed incidents."""

from collections import Counter
from html import escape
import json
from pathlib import Path


class ReportGenerator:
    def __init__(self, incidents, output_dir="output"):
        self.incidents = incidents
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_html(self, filename="report.html"):
        report_path = self.output_dir / filename
        rows = "\n".join(self._incident_row(incident) for incident in self.incidents)
        severity_counts = Counter(incident.severity for incident in self.incidents)
        type_counts = Counter(incident.incident_type for incident in self.incidents)
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>IT Incident Auto-Triage Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; color: #17202a; background: #f7f9fb; }}
    h1 {{ margin-bottom: 4px; }}
    .summary {{ display: flex; gap: 16px; flex-wrap: wrap; margin: 24px 0; }}
    .tile {{ background: white; border: 1px solid #d9e2ec; border-radius: 8px; padding: 14px 18px; min-width: 180px; }}
    .tile strong {{ display: block; font-size: 24px; margin-top: 6px; }}
    table {{ width: 100%; border-collapse: collapse; background: white; border: 1px solid #d9e2ec; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid #e6edf3; text-align: left; vertical-align: top; }}
    th {{ background: #203040; color: white; }}
    tr:last-child td {{ border-bottom: none; }}
    .severity-critical {{ color: #b00020; font-weight: bold; }}
    .severity-high {{ color: #c25a00; font-weight: bold; }}
    .severity-medium {{ color: #6b6b00; font-weight: bold; }}
    .severity-low {{ color: #1f6f43; font-weight: bold; }}
    code {{ white-space: nowrap; }}
  </style>
</head>
<body>
  <h1>IT Incident Auto-Triage Report</h1>
  <p>Generated after ticket creation across ServiceNow, Jira, and Azure Boards.</p>
  <section class="summary">
    <div class="tile">Total incidents<strong>{len(self.incidents)}</strong></div>
    <div class="tile">Critical incidents<strong>{severity_counts.get("critical", 0)}</strong></div>
    <div class="tile">Teams involved<strong>{len(set(i.assigned_team for i in self.incidents))}</strong></div>
    <div class="tile">Incident types<strong>{len(type_counts)}</strong></div>
  </section>
  <table>
    <thead>
      <tr>
        <th>ID</th>
        <th>Title</th>
        <th>Type</th>
        <th>Severity</th>
        <th>Assigned Team</th>
        <th>Tickets</th>
      </tr>
    </thead>
    <tbody>
      {rows}
    </tbody>
  </table>
</body>
</html>
"""
        report_path.write_text(html, encoding="utf-8")
        return report_path

    def export_json(self, filename="summary.json"):
        output_path = self.output_dir / filename
        output_path.write_text(
            json.dumps([incident.to_dict() for incident in self.incidents], indent=2),
            encoding="utf-8",
        )
        return output_path

    def _incident_row(self, incident):
        tickets = "<br>".join(
            f"<code>{escape(platform)}: {escape(str(ticket_id))}</code>"
            for platform, ticket_id in incident.ticket_ids.items()
        )
        return f"""<tr>
        <td>{escape(incident.id)}</td>
        <td>{escape(incident.title)}</td>
        <td>{escape(incident.incident_type)}</td>
        <td class="severity-{escape(incident.severity)}">{escape(incident.severity)}</td>
        <td>{escape(incident.assigned_team)}</td>
        <td>{tickets}</td>
      </tr>"""
