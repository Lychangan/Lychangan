# ETF分析历史查询脚本
# 使用: .data\history\query_history.ps1 [-EtfCode "159108"] [-Limit 20]

param(
    [string]$EtfCode = "",
    [int]$Limit = 20
)

$modulePath = Join-Path $PSScriptRoot "etf_db.psm1"
Import-Module $modulePath -Force

if ($EtfCode -ne "") {
    $results = Get-ETFAnalysisHistory -EtfCode $EtfCode -Limit $Limit
} else {
    $results = Get-ETFAnalysisHistory -Limit $Limit
}

$stats = Get-ETFAnalysisStats
Write-Host "===================================="
Write-Host "ETF分析历史数据库统计"
Write-Host "总记录数: $($stats.total_records)"
Write-Host "涉及ETF: $($stats.etf_count) 只"
Write-Host "最近分析: $($stats.last_analysis)"
Write-Host "===================================="

if ($results.Count -eq 0) {
    Write-Host "暂无分析记录。"
} else {
    Write-Host ""
    Write-Host "分析记录列表:"
    Write-Host "─── ────── ────────────────── ────────── ──────── ────"
    Write-Host "ID  ETF代码 ETF名称               分析日期    综合评分 风险"
    Write-Host "─── ────── ────────────────── ────────── ──────── ────"
    foreach ($r in $results) {
        $codeStr = if ($r.etf_code) { $r.etf_code.PadRight(8) } else { "".PadRight(8) }
        $nameStr = if ($r.etf_name) { $r.etf_name.Substring(0, [Math]::Min($r.etf_name.Length, 16)).PadRight(18) } else { "".PadRight(18) }
        $dateStr = if ($r.analysis_date) { $r.analysis_date.PadRight(12) } else { "".PadRight(12) }
        $scoreStr = if ($r.composite_score) { $r.composite_score.ToString("F2").PadRight(8) } else { "".PadRight(8) }
        $riskStr = if ($r.risk_level) { $r.risk_level.PadRight(4) } else { "".PadRight(4) }
        Write-Host "$($r.id.ToString().PadRight(3)) $codeStr $nameStr $dateStr $scoreStr $riskStr"
    }
    Write-Host "─── ────── ────────────────── ────────── ──────── ────"
}

# 如果查询了特定ETF，展示趋势对比
if ($EtfCode -ne "" -and $results.Count -gt 1) {
    Write-Host ""
    Write-Host "同ETF历史评分趋势对比:"
    Write-Host "日期        | 综合 宏观 行业 估值 技术 资金 趋势"
    Write-Host "──────────┼──────────────────────────────"
    foreach ($r in $results) {
        $d = if ($r.analysis_date) { $r.analysis_date } else { "        " }
        $c = if ($r.composite_score) { $r.composite_score.ToString("F1") } else { " " }
        $ma = if ($r.macro_score) { $r.macro_score.ToString() } else { " " }
        $ind = if ($r.industry_score) { $r.industry_score.ToString() } else { " " }
        $v = if ($r.valuation_score) { $r.valuation_score.ToString() } else { " " }
        $t = if ($r.technical_score) { $r.technical_score.ToString() } else { " " }
        $cap = if ($r.capital_score) { $r.capital_score.ToString() } else { " " }
        $tr = if ($r.trend_score) { $r.trend_score.ToString() } else { " " }
        Write-Host "$d | $c  $ma  $ind  $v   $t   $cap   $tr"
    }
}