<#
  ai-build-loop.ps1 — one bounded build handoff loop.

  Stage 0 builds from a spec. Each later stage consumes the previous stage's package as its
  spec input. Depth is explicit, capped at 3, and a failing stage stops the handoff.

  Builder contract:
    pwsh -NoProfile -File <Builder> -Spec <path> -Out <dir>
  The builder must write its artifact into <dir>. Nothing else is assumed.

  Usage:
    pwsh ./ai-build-loop.ps1 -Spec ./specs/add-endpoint.md -Builder ./builders/model-cli.ps1 `
      -OutDir ./builds/run-01 -Depth 1
#>
param(
  [Parameter(Mandatory)][string]$Spec,
  [Parameter(Mandatory)][string]$Builder,
  [Parameter(Mandatory)][string]$OutDir,
  [ValidateRange(0,3)][int]$Depth = 0,
  [string]$Record
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $Spec))   { throw "Spec not found: $Spec" }
if (-not (Test-Path -LiteralPath $Builder)){ throw "Builder not found: $Builder" }
if ($Depth -gt 3) { throw "Depth is capped at 3." }

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
if (-not $Record) { $Record = Join-Path $OutDir "ai-build-record.json" }

function Get-Manifest([string]$Dir) {
  $files = Get-ChildItem -LiteralPath $Dir -Recurse -File | Sort-Object FullName
  $lines = New-Object System.Collections.Generic.List[string]
  foreach ($f in $files) {
    $rel = $f.FullName.Substring($Dir.Length).TrimStart('\')
    $h = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower()
    $lines.Add(("{0}`t{1}`t{2}" -f $rel, $f.Length, $h))
  }
  return ,$lines
}

$stages = New-Object System.Collections.Generic.List[object]
$inputPath = (Resolve-Path -LiteralPath $Spec).Path

for ($i = 0; $i -le $Depth; $i++) {
  $stageDir = Join-Path $OutDir ("stage-{0}" -f $i)
  New-Item -ItemType Directory -Force -Path $stageDir | Out-Null
  $logDir = Join-Path $OutDir "logs"
  New-Item -ItemType Directory -Force -Path $logDir | Out-Null
  $log = Join-Path $logDir ("stage-{0}.log" -f $i)
  $started = Get-Date

  & pwsh -NoProfile -File $Builder -Spec $inputPath -Out $stageDir *> $log
  $code = $LASTEXITCODE
  $elapsed = [math]::Round(((Get-Date) - $started).TotalSeconds, 3)

  $lines = Get-Manifest $stageDir
  $manifestHash = $null
  if ($lines.Count -gt 0) {
    $mPath = Join-Path $stageDir "manifest.jsonl"
    [IO.File]::WriteAllLines($mPath, $lines, (New-Object Text.UTF8Encoding($false)))
    $manifestHash = (Get-FileHash -LiteralPath $mPath -Algorithm SHA256).Hash.ToLower()
    $lines = @($lines | Where-Object { $_ -notmatch 'manifest\.jsonl$' })
  }

  $stage = [ordered]@{
    stage              = $i
    input              = $inputPath
    builder            = $Builder
    exit_code          = $code
    seconds            = $elapsed
    artifact_count     = $lines.Count
    artifact_sha256    = $manifestHash
    log                = $log
  }
  $stages.Add($stage)

  if ($code -ne 0) {
    Write-Output "stage $i failed with exit code $code — handoff stopped"
    break
  }
  if ($lines.Count -eq 0) {
    Write-Output "stage $i produced no artifacts — handoff stopped"
    break
  }
  $inputPath = $stageDir
}

$rec = [ordered]@{
  document     = "OA-AI2-2026-12"
  captured_utc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
  spec         = $Spec
  builder      = $Builder
  depth        = $Depth
  stages       = $stages
  note         = "Each stage consumed the previous stage's package. Depth is explicit; failure stops the handoff."
}
$rec | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $Record -Encoding utf8

Write-Output "record: $Record"
$stages | ForEach-Object { Write-Output ("stage {0}: exit {1}, {2} artifacts, {3}s" -f $_.stage, $_.exit_code, $_.artifact_count, $_.seconds) }
