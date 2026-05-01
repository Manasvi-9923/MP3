# User Stories

These stories describe how the IT Incident Auto-Triage & Tracker should behave for an operations team. They are written as real product stories, not as hardcoded program data.

## Epic 1: Incident Intake

### Story 1: Load incident feed from JSON

As an IT operations analyst, I want to load incidents from a JSON file so that I can triage incidents received from monitoring, email, or security tools without editing Python code.

Acceptance criteria:

- The application accepts a JSON file path using `--data-file`.
- Each incident must include `id`, `title`, `description`, `reported_by`, `timestamp`, and `assigned_team`.
- The program validates the required fields before processing an incident.
- Invalid timestamps or missing fields stop the run with a clear error.

### Story 2: Process realistic incident narratives

As a support engineer, I want each incident record to contain a meaningful title and description so that classification is based on an incident story instead of a fixed lookup table.

Acceptance criteria:

- Incident type is derived from the title and description at runtime.
- Incident severity is derived from the title and description at runtime.
- The JSON file does not contain `type` or `severity` fields.
- The same code can process a different JSON file with new incident stories.

## Epic 2: Auto-Triage

### Story 3: Classify incident type

As a triage lead, I want incidents categorized as network, security, or application incidents so that the right team receives the ticket.

Acceptance criteria:

- Network incidents match indicators such as IP addresses, TCP, UDP, ICMP, VLAN, switches, DNS, packet loss, or firewalls.
- Security incidents match indicators such as unauthorized access, phishing, malware, ransomware, suspicious login, brute-force, or firewall rule findings.
- Application incidents match indicators such as exceptions, HTTP status codes, stack traces, service failures, API latency, or job failures.

### Story 4: Classify incident severity

As an incident commander, I want the tool to prioritize incidents consistently so that critical work is handled first.

Acceptance criteria:

- Critical incidents are sorted before high, medium, and low incidents.
- Production outages, offline systems, breaches, and ransomware are critical.
- Timeouts, unavailable services, failed operations, and exceptions are high unless the story clearly says non-production.
- Slow, degraded, warning, intermittent, phishing awareness, and packet-loss stories are medium.
- Minor review findings and non-production failures are low.

## Epic 3: Ticket Creation

### Story 5: Create platform tickets

As an operations team member, I want the tool to create matching tickets in ServiceNow, Jira, and Azure Boards so that teams can track the same incident across enterprise platforms.

Acceptance criteria:

- ServiceNow payload includes short description, description, urgency, category, and assignment group.
- Jira payload includes project key, summary, description, issue type, priority, and labels.
- Azure Boards payload uses JSON Patch fields for title, priority, and assigned user/team.
- Each returned ticket ID is stored on the processed incident.

### Story 6: Run safely in mock mode

As a trainee, I want to demonstrate the full workflow without live credentials so that the project can be evaluated in a classroom environment.

Acceptance criteria:

- `MOCK_API=True` skips live API calls.
- Mock ticket IDs are generated at runtime.
- Mock prefixes and project keys are configurable from environment variables.
- Payloads are printed so reviewers can confirm what would be sent.

## Epic 4: Reporting

### Story 7: Generate final report

As a manager, I want an HTML report after all ticket creation finishes so that I can review incident status in one place.

Acceptance criteria:

- The report is written to `output/report.html`.
- The report includes incident ID, title, type, severity, assigned team, and all platform ticket IDs.
- A JSON summary is also written to `output/summary.json`.
- Reports are generated after all selected incidents are processed.

### Story 8: Filter by severity

As an on-call engineer, I want to process only incidents at a selected severity so that I can focus on urgent work during a major event.

Acceptance criteria:

- The CLI accepts `--severity critical`, `--severity high`, `--severity medium`, or `--severity low`.
- Only matching incidents are pushed to the ticket platforms.
- The report contains only the selected incidents.
