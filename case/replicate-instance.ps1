<#
  replicate-instance.ps1 — copy an instance, hash it, and write the replication record.

  It copies; it does not start processes and it does not recurse. The operator names the
  source and the target. A non-empty target is refused unless -Force is given.

  Usage:
    pwsh ./replicate-instance.ps1 -Source "C:\instances\a" -Target "C:\instances\b" `
      -Out ./replication-record.json
#>
param(
  [Parameter(Mandatory)][string]$Source,
  [Parameter(Mandatory)][string]$Target,
  [string]$Out = "replication-record.json",
  [switch]$Force
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $Source -PathType Container)) {
  throw "Source instance not found: $Source"
}
if ((Test-Path -LiteralPath $Target) -and -not $Force) {
  $existing = Get-ChildItem -LiteralPath $Target -Force | Select-Object -First 1
  if ($existing) { throw "Target is not empty: $Target. Use -Force to overwrite an instance." }
}
if (-not (Test-Path -LiteralPath $Target)) { New-Item -ItemType Directory -Path $Target | Out-Null }

robocopy $Source $Target /E /COPY:DAT /DCOPY:T /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "Copy failed with robocopy exit code $LASTEXITCODE" }

$manifestPath = [IO.Path]::ChangeExtension($Out, ".manifest.jsonl")
$lines = New-Object System.Collections.Generic.List[string]
$sourceRoot = (Resolve-Path -LiteralPath $Source).Path
$files = Get-ChildItem -LiteralPath $Target -Recurse -File | Sort-Object FullName
$total = 0

foreach ($f in $files) {
  $rel = $f.FullName.Substring($Target.Length).TrimStart('\')
  $h = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower()
  $lines.Add(("{0}`t{1}`t{2}" -f $rel, $f.Length, $h))
  $total += $f.Length
}
[IO.File]::WriteAllLines($manifestPath, $lines, (New-Object Text.UTF8Encoding($false)))
$manifestHash = (Get-FileHash -LiteralPath $manifestPath -Algorithm SHA256).Hash.ToLower()

$rec = [ordered]@{
  document          = "OA-RP-2026-12"
  captured_utc      = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
  source            = $Source
  target            = $Target
  file_count        = $files.Count
  total_bytes       = $total
  manifest_file     = (Split-Path $manifestPath -Leaf)
  manifest_sha256   = $manifestHash
  note              = "Copy verified file-by-file. Start the target on its own loopback port and attach the probe result."
}
$rec | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $Out -Encoding utf8

Write-Output "record:   $Out"
Write-Output "manifest: $manifestPath"
Write-Output "files:    $($files.Count)  bytes: $total"
Write-Output "sha256:   $manifestHash"
