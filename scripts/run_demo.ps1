$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    $python = 'python'
}

Push-Location $root
& $python -m calendar_meeting_scheduling_agent run 'find slots for team-sync' --json-output
& $python -m calendar_meeting_scheduling_agent run 'draft proposal for team-sync' --json-output
& $python -m calendar_meeting_scheduling_agent run 'send invite for team-sync' --json-output
Pop-Location
