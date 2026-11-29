param([Parameter(Mandatory)][ValidateSet('base','fast','index')][string]$Variant, [string]$PreviousTrial)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$stateFile = Join-Path $root "latest-nvidia-depth-escort-prep-$Variant.json"
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class IntroWorkingSet {
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern bool SetProcessWorkingSetSizeEx(IntPtr process, UIntPtr minimum, UIntPtr maximum, uint flags);
}
'@
$nativeFixed = $Variant -eq 'index' -and $env:GTAVI_B35_INPLACE -ne '1'
$expectedInitial = if ($nativeFixed) { 8GB } else { 12GB }
$until = [DateTime]::Now.AddMinutes(4)
do {
    $game = $null
    if (Test-Path -LiteralPath $stateFile) {
        $state = Get-Content -Raw -LiteralPath $stateFile | ConvertFrom-Json
        if ($state.trial -ne $PreviousTrial) {
            $game = Get-Process victory -ErrorAction SilentlyContinue | Where-Object Path -eq $state.renderer
        }
    }
    if ($game -and $game.MaxWorkingSet.ToInt64() -eq $expectedInitial) { break }
    Start-Sleep -Milliseconds 500
} while ([DateTime]::Now -lt $until)
if (!$game -or $game.MaxWorkingSet.ToInt64() -ne $expectedInitial) { throw 'No new guarded renderer.' }
$minimum = $game.MinWorkingSet.ToInt64()
$log = Join-Path $state.trial 'benchmark-working-set.jsonl'
function Set-Ceiling([long]$bytes) {
    # HARDWS_MIN_DISABLE | HARDWS_MAX_ENABLE. The original process job and guard stay in charge.
    if (![IntroWorkingSet]::SetProcessWorkingSetSizeEx($game.Handle, [UIntPtr]::new([uint64]$minimum), [UIntPtr]::new([uint64]$bytes), 6)) {
        throw "Unable to set working-set quota: $([Runtime.InteropServices.Marshal]::GetLastWin32Error())"
    }
    $game.Refresh()
    if ($game.MaxWorkingSet.ToInt64() -ne $bytes) { throw 'Working-set readback did not match.' }
    @{utc_ms=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds(); limit_bytes=$bytes} |
        ConvertTo-Json -Compress | Add-Content -LiteralPath $log -Encoding utf8
}
Set-Ceiling 8GB
if ($nativeFixed -and $env:GTAVI_B35_RESIDENT -eq '1') {
    # Give the renderer more resident pages only after entering the measured cell.
    # The original process/job limits and the native pressure monitor stay active.
    $current = 8GB
    $roomy = 0
    $retreated = $false
    $cell = Join-Path $state.trial 'driver-cell-window.png'
    while (!$game.HasExited) {
        Start-Sleep -Seconds 2
        $game.Refresh()
        if ($game.HasExited) { break }
        if (!(Test-Path -LiteralPath $cell)) { continue }
        $available = (Get-CimInstance Win32_OperatingSystem -Property FreePhysicalMemory).FreePhysicalMemory * 1KB
        if ($current -gt 8GB -and $available -lt 4.75GB) {
            Set-Ceiling 8GB
            $current = 8GB
            $retreated = $true
        }
        if ($retreated -or $current -ge 10GB) { continue }
        $roomy = if ($available -ge 6.25GB) { $roomy + 1 } else { 0 }
        if ($roomy -ge 3) {
            $current += 1GB
            Set-Ceiling $current
            $roomy = 0
        }
    }
    return
}
if ($nativeFixed) { return }
# The pipeline-wait comparison uses the same ceiling throughout the extra waiting period.
if ('1' -in @($env:GTAVI_B35_SETTLE, $env:GTAVI_B35_PAGES, $env:GTAVI_B35_PENDING, $env:GTAVI_B35_FILTER)) { return }
$deadline = [DateTime]::Now.AddMinutes(13)
while (!$game.HasExited -and [DateTime]::Now -lt $deadline) {
    if (Test-Path -LiteralPath (Join-Path $state.trial 'driver-cell-window.png')) {
        $available = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory * 1KB
        if ($available -ge 8.5GB) { Set-Ceiling 12GB; break }
        if (Test-Path -LiteralPath (Join-Path $state.trial 'cell-begin-ms.txt')) { break }
    }
    Start-Sleep -Seconds 2
    $game.Refresh()
}
