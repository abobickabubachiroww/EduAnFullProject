$ErrorActionPreference = "Stop"

Set-Location "C:\Users\SystemX\Desktop\EDUAnalyticsFULL"

Write-Host "Checking for Docker image updates..."

docker compose pull

if ($LASTEXITCODE -ne 0) {
    Write-Host "Image download failed"
    exit 1
}

docker compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "Container update failed"
    exit 1
}

Write-Host "Containers successfully updated"