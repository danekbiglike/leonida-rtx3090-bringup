param([Parameter(Mandatory)][string]$Trial, [Parameter(Mandatory)][string]$OutputFile)
$ErrorActionPreference = 'Stop'
$marker = Join-Path $Trial 'walk-start.txt'
$deadline = [datetime]::UtcNow.AddMinutes(18)
while (!(Test-Path -LiteralPath $marker)) {
    if ((Test-Path -LiteralPath (Join-Path $Trial 'stop-reason.txt')) -or [datetime]::UtcNow -ge $deadline) {
        throw 'No escort start before the trial finished'
    }
    Start-Sleep -Milliseconds 600
}
$start = [long](Get-Content -LiteralPath $marker -Raw)
function Get-EscortSample([long]$Offset) {
    while ([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() -lt $start + $Offset) {
        Start-Sleep -Milliseconds 200
    }
    $before = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
    $cores = @(Get-CimInstance Win32_PerfRawData_PerfOS_Processor)
    $after = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
    if ($before -lt $start -or $after -gt $start + 120000) { throw 'CPU reading outside the escort interval' }
    [pscustomobject]@{Cores=$cores; Before=$before; After=$after}
}
$first = Get-EscortSample 5000
$last = Get-EscortSample 110000
$lookup = @{}
foreach ($row in $first.Cores) { $lookup[$row.Name] = $row }
$report = foreach ($row in $last.Cores) {
    $old = $lookup[$row.Name]
    if (!$old) { throw 'Logical processor set changed' }
    $elapsed = [decimal]$row.Timestamp_Sys100NS - $old.Timestamp_Sys100NS
    $idle = [decimal]$row.PercentProcessorTime - $old.PercentProcessorTime
    if ($elapsed -le 0 -or $idle -lt 0) { throw 'Invalid processor counters' }
    [pscustomobject]@{
        logical_processor = $row.Name
        system_busy_percent = (100 * (1 - $idle / $elapsed)).ToString('F2', [cultureinfo]::InvariantCulture)
        first_read_begin_offset_ms = $first.Before - $start
        first_read_end_offset_ms = $first.After - $start
        last_read_begin_offset_ms = $last.Before - $start
        last_read_end_offset_ms = $last.After - $start
    }
}
$report | Export-Csv -LiteralPath $OutputFile -NoTypeInformation -Encoding utf8
