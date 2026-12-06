$ErrorActionPreference = "Stop"

$root = Join-Path $PSScriptRoot ".."
$root = (Resolve-Path $root).Path
Set-Location $root

Write-Host "Running Python compile checks..."
python -m py_compile "generate_and_send.py" "generate_and_send_import.py" "generate_employee_schedules.py"

Write-Host "Checking leaves data matches the schedule JSON files..."
python "scripts/ci_guard_leaves_data.py"
if ($LASTEXITCODE -ne 0) { throw "Leaves data could not be rebuilt from the schedule JSON files. Check the schedule JSON files for errors." }

Write-Host "Health check passed."
