"""Configuration for the incident tracker.

All runtime settings come from environment variables with safe mock-mode
fallbacks. Real credentials should never be written into the source files.
"""

import os

MOCK_API = os.getenv("MOCK_API", "true").lower() in {"1", "true", "yes", "on"}

SERVICENOW_INSTANCE = os.getenv("SERVICENOW_INSTANCE", "training-lab")
SERVICENOW_BASE_URL = os.getenv("SERVICENOW_BASE_URL") or (
    f"https://{SERVICENOW_INSTANCE}.service-now.com/api/now/table/incident"
)
SERVICENOW_USERNAME = os.getenv("SERVICENOW_USERNAME", "")
SERVICENOW_PASSWORD = os.getenv("SERVICENOW_PASSWORD", "")
SERVICENOW_MOCK_PREFIX = os.getenv("SERVICENOW_MOCK_PREFIX", "SNOW")

JIRA_DOMAIN = os.getenv("JIRA_DOMAIN", "training-lab")
JIRA_BASE_URL = os.getenv("JIRA_BASE_URL") or (
    f"https://{JIRA_DOMAIN}.atlassian.net/rest/api/3/issue"
)
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN", "")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "TRIAGE")

AZURE_BOARDS_ORG = os.getenv("AZURE_BOARDS_ORG", "training-org")
AZURE_BOARDS_PROJECT = os.getenv("AZURE_BOARDS_PROJECT", "incident-tracker")
AZURE_BOARDS_BASE_URL = os.getenv("AZURE_BOARDS_BASE_URL") or (
    f"https://dev.azure.com/{AZURE_BOARDS_ORG}/{AZURE_BOARDS_PROJECT}"
    "/_apis/wit/workitems/$Bug?api-version=7.1"
)
AZURE_BOARDS_PAT = os.getenv("AZURE_BOARDS_PAT", "")
AZURE_BOARDS_MOCK_START_ID = int(os.getenv("AZURE_BOARDS_MOCK_START_ID", "1001"))
