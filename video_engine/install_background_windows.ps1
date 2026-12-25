$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) { throw "Execute install_windows.ps1 primeiro." }
$Tasks = @(
  @{ Name = "FRAME STUDIO Worker"; Args = "-m video_engine.worker" },
  @{ Name = "FRAME STUDIO API"; Args = "-m uvicorn server.main:app --host 127.0.0.1 --port 8001" }
)
foreach ($Item in $Tasks) {
  $Action = New-ScheduledTaskAction -Execute $Python -Argument $Item.Args -WorkingDirectory $Root
  $Trigger = New-ScheduledTaskTrigger -AtLogOn
  $Settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -StartWhenAvailable
  $Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
  Register-ScheduledTask -TaskName $Item.Name -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Force | Out-Null
  Start-ScheduledTask -TaskName $Item.Name
  Write-Host "Tarefa iniciada: $($Item.Name)"
}
Write-Host "O motor e a API continuam em execução ao fechar o navegador. O PC precisa ficar ligado e sem suspensão."
