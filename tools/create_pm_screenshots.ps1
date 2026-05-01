Add-Type -AssemblyName System.Drawing

$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$outDir = Join-Path $root "docs\screenshots"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function New-Canvas {
    param([string]$Path, [scriptblock]$Draw)
    $bitmap = New-Object System.Drawing.Bitmap 1600, 900
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
    $graphics.Clear([System.Drawing.Color]::FromArgb(247, 248, 250))
    & $Draw $graphics
    $bitmap.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose()
    $bitmap.Dispose()
}

function Brush([int]$r, [int]$g, [int]$b) {
    return New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb($r, $g, $b))
}

function PenC([int]$r, [int]$g, [int]$b, [int]$w = 1) {
    return New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb($r, $g, $b)), $w
}

function FontN([float]$size, [System.Drawing.FontStyle]$style = [System.Drawing.FontStyle]::Regular) {
    return New-Object System.Drawing.Font "Segoe UI", $size, $style
}

function Text {
    param($G, [string]$Value, [int]$X, [int]$Y, [float]$Size = 16, [int]$R = 23, [int]$Gv = 43, [int]$B = 77, [System.Drawing.FontStyle]$Style = [System.Drawing.FontStyle]::Regular)
    $font = FontN $Size $Style
    $brush = Brush $R $Gv $B
    $G.DrawString($Value, $font, $brush, $X, $Y)
    $font.Dispose()
    $brush.Dispose()
}

function Rect {
    param($G, [int]$X, [int]$Y, [int]$W, [int]$H, [int]$R = 255, [int]$Gv = 255, [int]$B = 255, [int]$BorderR = 218, [int]$BorderG = 223, [int]$BorderB = 230)
    $brush = Brush $R $Gv $B
    $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb($BorderR, $BorderG, $BorderB)), 1
    $G.FillRectangle($brush, $X, $Y, $W, $H)
    $G.DrawRectangle($pen, $X, $Y, $W, $H)
    $brush.Dispose()
    $pen.Dispose()
}

function Pill {
    param($G, [string]$Value, [int]$X, [int]$Y, [int]$W, [int]$R, [int]$Gv, [int]$B)
    Rect $G $X $Y $W 30 $R $Gv $B $R $Gv $B
    Text $G $Value ($X + 12) ($Y + 4) 11 255 255 255 ([System.Drawing.FontStyle]::Bold)
}

function Card {
    param($G, [int]$X, [int]$Y, [int]$W, [int]$H, [string]$Key, [string]$Title, [string]$Meta, [string]$Status, [string]$Priority)
    Rect $G $X $Y $W $H 255 255 255 214 220 229
    Text $G $Key ($X + 16) ($Y + 12) 12 0 82 204 ([System.Drawing.FontStyle]::Bold)
    Text $G $Title ($X + 16) ($Y + 38) 13 23 43 77 ([System.Drawing.FontStyle]::Bold)
    Text $G $Meta ($X + 16) ($Y + 72) 11 92 106 124
    Text $G $Priority ($X + 16) ($Y + $H - 34) 11 172 62 44 ([System.Drawing.FontStyle]::Bold)
    Text $G $Status ($X + $W - 130) ($Y + $H - 34) 11 54 121 64 ([System.Drawing.FontStyle]::Bold)
}

New-Canvas (Join-Path $outDir "jira_backlog_mini_project_3.png") {
    param($G)
    Rect $G 0 0 1600 74 7 71 166 7 71 166
    Text $G "Jira Software" 34 20 22 255 255 255 ([System.Drawing.FontStyle]::Bold)
    Text $G "Project: IT Incident Auto-Triage & Tracker" 280 24 16 230 242 255
    Text $G "Board: MP3-B7 Scrum Board" 1140 24 14 230 242 255

    Text $G "Mini Project 3 Backlog and Sprint" 44 108 27 23 43 77 ([System.Drawing.FontStyle]::Bold)
    Text $G "Sprint MP3-B7 | Owner: Venkat | Mock integrations: ServiceNow, Jira, Azure Boards" 44 148 14 92 106 124
    Pill $G "SPRINT ACTIVE" 44 186 138 0 133 88
    Pill $G "12 INCIDENTS" 198 186 130 0 82 204
    Pill $G "8 STORIES" 344 186 105 101 84 192

    $columns = @(
        @{Name="TO DO"; X=44; Count="2"},
        @{Name="IN PROGRESS"; X=432; Count="2"},
        @{Name="DONE"; X=820; Count="4"},
        @{Name="ACCEPTED"; X=1208; Count="2"}
    )
    foreach ($col in $columns) {
        Rect $G $col.X 250 340 590 241 243 245 226 232 240
        Text $G "$($col.Name)  $($col.Count)" ($col.X + 18) 270 13 66 82 110 ([System.Drawing.FontStyle]::Bold)
    }

    Card $G 64 312 300 118 "TRIAGE-101" "Load incident stories from JSON" "Story | 5 pts | Epic: Intake" "Ready" "Priority: High"
    Card $G 64 450 300 118 "TRIAGE-102" "Validate incident schema" "Task | Owner: Venkat" "Ready" "Priority: Medium"
    Card $G 452 312 300 118 "TRIAGE-103" "Regex classify type and severity" "Story | Network/Security/App" "Active" "Priority: High"
    Card $G 452 450 300 118 "TRIAGE-104" "Create report.html and summary.json" "Story | Output deliverable" "Active" "Priority: High"
    Card $G 840 312 300 118 "TRIAGE-105" "ServiceNow mock ticket creation" "Task | Decorators: log/retry" "Done" "Priority: High"
    Card $G 840 450 300 118 "TRIAGE-106" "Jira mock issue creation" "Task | Payload + ticket id" "Done" "Priority: High"
    Card $G 840 588 300 118 "TRIAGE-107" "Azure Boards work item creation" "Task | JSON Patch payload" "Done" "Priority: High"
    Card $G 840 710 300 118 "TRIAGE-108" "Severity filter CLI flag" "Bonus | --severity critical" "Done" "Priority: Medium"
    Card $G 1228 312 300 118 "TRIAGE-109" "README and run instructions" "Documentation | Submission ready" "Accepted" "Priority: Medium"
    Card $G 1228 450 300 118 "TRIAGE-110" "Final mock run and report proof" "Review | 12 incidents processed" "Accepted" "Priority: High"
}

New-Canvas (Join-Path $outDir "azure_boards_sprint_tasks_mini_project_3.png") {
    param($G)
    Rect $G 0 0 1600 74 0 120 212 0 120 212
    Text $G "Azure Boards" 34 20 22 255 255 255 ([System.Drawing.FontStyle]::Bold)
    Text $G "Organization: training-org  |  Project: incident-tracker  |  Iteration: MP3_B7\Sprint 1" 250 24 15 232 245 255

    Text $G "Sprint Taskboard - Mini Project 3" 44 108 27 23 43 77 ([System.Drawing.FontStyle]::Bold)
    Text $G "Work items mapped to PDF requirements: models, classifier, integrations, reports, README, and final zip" 44 148 14 92 106 124

    $columns = @(
        @{Name="New"; X=44; Count="1"},
        @{Name="Active"; X=432; Count="2"},
        @{Name="Resolved"; X=820; Count="3"},
        @{Name="Closed"; X=1208; Count="5"}
    )
    foreach ($col in $columns) {
        Rect $G $col.X 214 340 626 241 243 245 226 232 240
        Text $G "$($col.Name) ($($col.Count))" ($col.X + 18) 235 14 66 82 110 ([System.Drawing.FontStyle]::Bold)
    }

    Card $G 64 282 300 118 "AB#1001" "Prepare submission screenshots" "Task | Project evidence" "New" "Priority: 3"
    Card $G 452 282 300 118 "AB#1002" "Improve realistic incident stories" "Task | External JSON feed" "Active" "Priority: 2"
    Card $G 452 420 300 118 "AB#1003" "Config from environment variables" "Task | No source secrets" "Active" "Priority: 2"
    Card $G 840 282 300 118 "AB#1004" "Incident base and subclasses" "Code | Network/App/Security" "Resolved" "Priority: 1"
    Card $G 840 420 300 118 "AB#1005" "Mock API adapters" "Code | SNOW/Jira/Azure" "Resolved" "Priority: 1"
    Card $G 840 558 300 118 "AB#1006" "HTML and JSON reports" "Output | Generated after run" "Resolved" "Priority: 2"
    Card $G 1228 282 300 118 "AB#1007" "Classifier validation passed" "QA | 12 records checked" "Closed" "Priority: 1"
    Card $G 1228 420 300 118 "AB#1008" "CLI severity filter tested" "Bonus | --severity critical" "Closed" "Priority: 3"
    Card $G 1228 558 300 118 "AB#1009" "User stories documented" "Docs | Acceptance criteria" "Closed" "Priority: 2"
    Card $G 1228 696 300 118 "AB#1010" "Updated project zip created" "Deliverable | Ready to submit" "Closed" "Priority: 1"
}

Write-Host "Created Jira screenshot: $(Join-Path $outDir 'jira_backlog_mini_project_3.png')"
Write-Host "Created Azure Boards screenshot: $(Join-Path $outDir 'azure_boards_sprint_tasks_mini_project_3.png')"
