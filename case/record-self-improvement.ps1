<#
  record-self-improvement.ps1 — capture a real improvement cycle into a dated, hashed record.

  It records what you measured. It does not measure anything for you, and it refuses to run
  without the cycle log, so no record can be produced from opinion.

  Usage:
    pwsh ./record-self-improvement.ps1 `
      -Metric "suite pass rate" `
      -Baseline 0.71 -After 0.94 `
      -Cycles 12 `
      -Change "bounded repair stage added between cycles" `
      -Record ./cycle-log.txt `
      -Out ./self-improvement-2026-12.json

  Output: a JSON record, its SHA-256, and a manifest line for the page.
#>
param(
  [Parameter(Mandatory)][string]$Metric,
  [Parameter(Mandatory)][double]$Baseline,
  [Parameter(Mandatory)][double]$After,
  [Parameter(Mandatory)][int]$Cycles,
  [Parameter(Mandatory)][string]$Change,
  [Parameter(Mandatory)][string]$Record,
  [string]$Out = "self-improvement-record.json"
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $Record)) {
  throw "Cycle log not found: $Record. A record cannot be produced without the log."
}
$log = Get-Item -LiteralPath $Record
if ($log.Length -eq 0) { throw "Cycle log is empty: $Record" }
if ($Cycles -le 0) { throw "Cycles must be a positive integer." }

$delta = [math]::Round($After - $Baseline, 6)
$percent = if ($Baseline -ne 0) { [math]::Round((($After - $Baseline) / [math]::Abs($Baseline)) * 100, 2) } else { $null }

$hash = (Get-FileHash -LiteralPath $Record -Algorithm SHA256).Hash.ToLower()

$rec = [ordered]@{
  document      = "OA-SI-2026-12"
  captured_utc  = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
  metric        = $Metric
  baseline      = $Baseline
  after         = $After
  delta         = $delta
  percent       = $percent
  cycles        = $Cycles
  change        = $Change
  record_file   = $log.Name
  record_sha256 = $hash
  note          = "Values are as supplied by the operator; the record file is the evidence."
}

$rec | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $Out -Encoding utf8

Write-Output "record:   $Out"
Write-Output "metric:   $Metric"
Write-Output "baseline: $Baseline  after: $After  delta: $delta  (${percent}%)"
Write-Output "cycles:   $Cycles"
Write-Output "sha256:   $hash  ($($log.Name))"
Write-Output ""
Write-Output "manifest line:"
Write-Output ("{0}  {1}  {2}" -f $hash.Substring(0,8).ToUpper(), $log.Name, (Split-Path $Out -Leaf))
