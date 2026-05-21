# ETF分析结果保存脚本
# 使用: .data\history\save_analysis.ps1
# 功能: 将ETF分析结果存入SQLite历史数据库
#
# 用法（导入模块后调用）:
#   Import-Module "完整路径\etf_db.psm1" -Force
#   Save-ETFAnalysis -Data @{...}

param(
    [hashtable]$Data
)

$modulePath = Join-Path $PSScriptRoot "etf_db.psm1"
Import-Module $modulePath -Force

if ($Data) {
    $result = Save-ETFAnalysis -Data $Data
    Write-Host "分析记录已保存成功，影响行数: $result"
} else {
    Write-Host "用法: 传入 -Data @{...} hashtable 参数"
}