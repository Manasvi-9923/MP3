# IT Incident Auto-Triage & Tracker
# Name - B-7 Manasvi Rajendra Shewale

Python CLI mini-project that reads real-world-style IT incident stories from an external JSON file, classifies each incident by type and severity, creates tickets in ServiceNow, Jira, and Azure Boards, then writes HTML and JSON reports.

## Requirements

- Python 3.x
- No database
- No live API credentials required because `MOCK_API=True` by default
- Incident records are not hardcoded in Python. They are loaded from `data/incidents.json` or from the file supplied through `--data-file`.

## Project Layout

```text
incident_tracker/
  main.py
  config.py
  models/
  services/
  utils/
  data/incidents.json
  output/report.html
```

## Run

From this folder:

```powershell
python main.py
```

Filter by severity:

```powershell
python main.py --severity critical
```

Use a custom input file:

```powershell
python main.py --data-file data/incidents.json --batch-size 3
```

Use another incident feed without changing source code:

```powershell
python main.py --data-file C:\path\to\incidents.json
```

## Outputs

- `output/report.html`
- `output/summary.json`

## Configuration

`config.py` reads credentials from environment variables. Mock mode is enabled unless `MOCK_API=false` is set.

Relevant variables:

- `MOCK_API`
- `SERVICENOW_BASE_URL`
- `SERVICENOW_INSTANCE`
- `SERVICENOW_USERNAME`
- `SERVICENOW_PASSWORD`
- `SERVICENOW_MOCK_PREFIX`
- `JIRA_BASE_URL`
- `JIRA_DOMAIN`
- `JIRA_EMAIL`
- `JIRA_API_TOKEN`
- `JIRA_PROJECT_KEY`
- `AZURE_BOARDS_BASE_URL`
- `AZURE_BOARDS_ORG`
- `AZURE_BOARDS_PROJECT`
- `AZURE_BOARDS_PAT`
- `AZURE_BOARDS_MOCK_START_ID`

## User Stories

The Scrum user stories and acceptance criteria are documented in `docs/user_stories.md`.

## Project Management Screenshots

Demo project-management screenshots for submission are included in:

- `docs/screenshots/jira_backlog_mini_project_3.png`
- `docs/screenshots/azure_boards_sprint_tasks_mini_project_3.png`

These screenshots document the Jira/Azure Boards work tracking expected for the mini project. They are mock/demo evidence for the classroom project because the API integrations run in mock mode.
