# ETF投资分析 - JSON历史数据库模块
# 使用PowerShell原生JSON，无需外部依赖
# 路径: .data\history\etf_db.psm1

$Script:DataPath = Join-Path $PSScriptRoot "etf_history.json"

function Initialize-ETFDatabase {
    if (-not (Test-Path $Script:DataPath)) {
        '{"records":[]}' | Set-Content $Script:DataPath -Encoding UTF8
    }
}

function Get-Records {
    Initialize-ETFDatabase
    $content = Get-Content $Script:DataPath -Encoding UTF8 -Raw
    $db = $content | ConvertFrom-Json
    $records = $db.records
    if ($null -eq $records) { return @() }
    return @($records)
}

function Write-Records {
    param($records)
    Initialize-ETFDatabase
    # 手动构造JSON确保数组格式正确
    $json = '{"records":['
    $first = $true
    foreach ($r in $records) {
        if (-not $first) { $json += ',' }
        $first = $false
        $json += ($r | ConvertTo-Json -Depth 3 -Compress)
    }
    $json += ']}'
    $json | Set-Content $Script:DataPath -Encoding UTF8
}

function Save-ETFAnalysis {
    param([hashtable]$Data)

    Initialize-ETFDatabase
    $records = Get-Records

    $nextId = 1
    if ($records.Count -gt 0) {
        $maxId = ($records | ForEach-Object { $_.id } | Measure-Object -Maximum).Maximum
        $nextId = $maxId + 1
    }

    $now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $record = [PSCustomObject]@{
        id = $nextId
        etf_code = $Data.etf_code
        etf_name = $Data.etf_name
        analysis_date = $Data.analysis_date
        etf_type = $Data.etf_type
        tracking_index = $Data.tracking_index
        fund_size = $Data.fund_size
        nav_price = $Data.nav_price
        market_price = $Data.market_price
        inception_return = $Data.inception_return
        composite_score = $Data.composite_score
        risk_level = $Data.risk_level
        macro_score = $Data.macro_score
        industry_score = $Data.industry_score
        valuation_score = $Data.valuation_score
        technical_score = $Data.technical_score
        capital_score = $Data.capital_score
        trend_score = $Data.trend_score
        operation_advice = $Data.operation_advice
        buy_plan = $Data.buy_plan
        stop_loss = $Data.stop_loss
        take_profit_short = $Data.take_profit_short
        take_profit_mid = $Data.take_profit_mid
        sharp_review = $Data.sharp_review
        macro_comment = $Data.macro_comment
        industry_comment = $Data.industry_comment
        tech_comment = $Data.tech_comment
        capital_comment = $Data.capital_comment
        created_at = $now
    }

    $newRecords = @($record) + @($records)
    Write-Records -records $newRecords
    return $nextId
}

function Get-ETFAnalysisHistory {
    param(
        [string]$EtfCode = "",
        [int]$Limit = 50
    )

    $records = Get-Records
    if ($EtfCode -ne "") {
        $records = @($records | Where-Object { $_.etf_code -eq $EtfCode })
    }
    return $records | Select-Object -First $Limit
}

function Remove-ETFAnalysis {
    param([int]$Id)

    $records = Get-Records
    $newRecords = @($records | Where-Object { $_.id -ne $Id })
    $removed = ($records.Count - $newRecords.Count)
    Write-Records -records $newRecords
    return $removed
}

function Get-ETFAnalysisStats {
    $records = Get-Records
    $total = $records.Count
    $etfCodes = @($records | Select-Object -ExpandProperty etf_code -Unique)
    $etfCount = $etfCodes.Count
    $lastAnalysis = if ($total -gt 0) { $records[0].created_at } else { $null }

    return [PSCustomObject]@{
        total_records = $total
        etf_count = $etfCount
        last_analysis = $lastAnalysis
    }
}

Export-ModuleMember -Function Initialize-ETFDatabase, Save-ETFAnalysis, Get-ETFAnalysisHistory, Remove-ETFAnalysis, Get-ETFAnalysisStats