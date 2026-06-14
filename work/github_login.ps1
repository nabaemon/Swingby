$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "GitHub login for publishing nabaemon/Swingby"
Write-Host ""
Write-Host "Follow the Git Credential Manager instructions below."
Write-Host "If it shows a device code, open the shown URL and enter the code."
Write-Host "Use the nabaemon GitHub account."
Write-Host ""

git credential-manager github login --no-ui

Write-Host ""
Write-Host "Registered GitHub accounts:"
git credential-manager github list
Write-Host ""
Read-Host "Return to Codex and type ログインした, then press Enter here to close"
