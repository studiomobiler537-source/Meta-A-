$ErrorActionPreference = "Stop"
Unregister-ScheduledTask -TaskName "FRAME STUDIO Worker" -Confirm:$false -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "FRAME STUDIO API" -Confirm:$false -ErrorAction SilentlyContinue
Write-Host "Tarefas do FRAME STUDIO removidas."
