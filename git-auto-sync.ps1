<#
.SYNOPSIS
    Git 自动同步脚本 - 监控工作区变更并自动 commit + push 到 GitHub
.DESCRIPTION
    将此脚本配置为定时任务或手动运行，自动将变更推送到 GitHub
    适合 Trae 编辑器项目目录使用
#>

param(
    [string]$WatchPath = "d:\work\work space",
    [int]$IntervalSeconds = 30
)

$ErrorActionPreference = "SilentlyContinue"

function Sync-GitRepo {
    param([string]$RepoPath)

    Push-Location $RepoPath

    # 检查是否是 Git 仓库
    if (-not (Test-Path ".git")) {
        Pop-Location
        return $false
    }

    # 检查是否有变更
    $status = git status --porcelain 2>$null
    if ([string]::IsNullOrWhiteSpace($status)) {
        Pop-Location
        return $false
    }

    # 自动 add + commit + push
    git add -A 2>$null
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    git commit -m "auto-sync: $timestamp" --allow-empty-message 2>$null
    git push 2>$null

    if ($LASTEXITCODE -eq 0) {
        Write-Host "[$timestamp] Synced: $RepoPath" -ForegroundColor Green
    } else {
        Write-Host "[$timestamp] Push failed: $RepoPath (may need initial setup)" -ForegroundColor Yellow
    }

    Pop-Location
    return $true
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Git Auto-Sync for Trae" -ForegroundColor Cyan
Write-Host "  Watch: $WatchPath" -ForegroundColor Cyan
Write-Host "  Interval: ${IntervalSeconds}s" -ForegroundColor Cyan
Write-Host "  Press Ctrl+C to stop" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 首次运行时，检查工作区下的所有 Git 仓库并初始化
Write-Host "`n[Init] Scanning for Git repositories..." -ForegroundColor Yellow
$gitRepos = @()
Get-ChildItem -Path $WatchPath -Directory -Recurse -Depth 2 | ForEach-Object {
    if (Test-Path "$($_.FullName)\.git") {
        $gitRepos += $_.FullName
        Write-Host "  Found repo: $($_.FullName)" -ForegroundColor Gray
    }
}

if ($gitRepos.Count -eq 0) {
    Write-Host "  No Git repos found. Will create one for the workspace." -ForegroundColor Yellow
    Push-Location $WatchPath
    git init 2>$null
    git branch -M main 2>$null
    Pop-Location
    $gitRepos += $WatchPath
}

# 首次同步
foreach ($repo in $gitRepos) {
    Sync-GitRepo -RepoPath $repo
}

# 持续监控循环
Write-Host "`n[Watching] Checking every ${IntervalSeconds} seconds..." -ForegroundColor Green
while ($true) {
    Start-Sleep -Seconds $IntervalSeconds
    foreach ($repo in $gitRepos) {
        Sync-GitRepo -RepoPath $repo
    }
}
