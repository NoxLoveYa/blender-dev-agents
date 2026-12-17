<#
.SYNOPSIS
Installs the blender agent, its skills and (when present) the local course transcripts for every project.

.EXAMPLE
./install.ps1
Checks the agent and skill files, then copies them into ~/.config/opencode.

.EXAMPLE
./install.ps1 -Link
Same, but each skill is a junction to this checkout, so a git pull updates it.

.EXAMPLE
./install.ps1 -WhatIf
Shows every copy and removal without doing any.

.EXAMPLE
./install.ps1 -Uninstall
Removes what this script installed (the agent, the skills of this repo, the transcripts).
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    # Make each skill a junction to this checkout instead of a copy.
    [switch] $Link,
    # Only check the agent and skill files; install nothing.
    [switch] $Check,
    # Remove the agent, the skills of this repo and the transcripts from the target.
    [switch] $Uninstall,
    # The OpenCode config folder to install into.
    [string] $Target = (Join-Path $HOME ".config/opencode")
)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$agentFile = Join-Path $root "agents/blender.md"
$skillsRoot = Join-Path $root "skills"
$transcripts = Join-Path $root "transcripts"
$hub = "blender-hub"
# Skills an older version of this repo shipped and no longer does: removed on install.
$retired = @()
# blender-* words that are not skill IDs (repo, folder and tool names); other packs' IDs are not checked either.
$notSkills = @("blender-dev-agents", "blender-transcripts", "blender-mcp", "blender-model-brief")
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
# -WhatIf is read once and cleared: Invoke-Step decides, and the cmdlets used for reading stay quiet.
$dry = [bool] $WhatIfPreference
$WhatIfPreference = $false

function Read-Text([string] $path) { [IO.File]::ReadAllText($path).Replace("`r`n", "`n") }
function Get-Frontmatter([string] $text) {
    $m = [regex]::Match($text, '(?s)^---\n(.*?)\n---(\n|$)')
    if ($m.Success) { $m.Groups[1].Value } else { $null }
}
function Test-Junction([string] $path) {
    [bool]((Get-Item $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)
}
# A junction is removed as a junction, so the folder it points to survives.
function Remove-Folder([string] $path) {
    if (Test-Junction $path) { (Get-Item $path -Force).Delete() } else { Remove-Item $path -Recurse -Force }
}
# Runs the action, or only says what it would do under -WhatIf.
function Invoke-Step([string] $message, [scriptblock] $action) {
    if ($dry) { "  would $message" } else { & $action; "  $message" }
}

$skillDirs = @(Get-ChildItem $skillsRoot -Directory)
$agentDest = Join-Path $Target "agents/blender.md"
$skillsDest = Join-Path $Target "skills"
$transcriptsDest = Join-Path $Target "blender-transcripts"

if ($Uninstall) {
    "uninstall from $Target"
    if (Test-Path $agentDest) { Invoke-Step "remove $agentDest" { Remove-Item $agentDest -Force } }
    foreach ($name in @($skillDirs | ForEach-Object Name) + $retired) {
        $path = Join-Path $skillsDest $name
        if (Test-Path $path) { Invoke-Step "remove skill $name" { Remove-Folder $path } }
    }
    if (Test-Path $transcriptsDest) { Invoke-Step "remove $transcriptsDest" { Remove-Folder $transcriptsDest } }
    $backups = Join-Path $Target "backups"
    if (Test-Path $backups) { "kept $backups (the skills this install replaced); delete it by hand when you no longer need them" }
    return
}

# 1. Check (always).
$problems = @()
$warnings = @()
$agentText = Read-Text $agentFile
$agentHead = Get-Frontmatter $agentText
foreach ($field in "description", "mode", "model") {
    if (-not $agentHead -or $agentHead -notmatch "(?m)^${field}: \S") { $problems += "agents/blender.md: no '${field}:' in its frontmatter" }
}
if ((Get-Item $agentFile).Length -gt 5120) { $warnings += "agents/blender.md is over 5 KB" }

$ids = @($skillDirs | ForEach-Object Name)
foreach ($dir in $skillDirs) {
    $id = $dir.Name
    $file = Join-Path $dir.FullName "SKILL.md"
    if (-not (Test-Path $file)) { $problems += "skills/${id}: no SKILL.md"; continue }
    $text = Read-Text $file
    $head = Get-Frontmatter $text
    if (-not $head) { $problems += "skills/${id}/SKILL.md: no frontmatter"; continue }
    $name = [regex]::Match($head, '(?m)^name:\s*"?([^"\n]*?)"?\s*$').Groups[1].Value
    if ($name -ne $id) { $problems += "skills/${id}/SKILL.md: name is '$name', not '$id'" }
    if ($head -notmatch '(?m)^description:\s*\S') { $problems += "skills/${id}/SKILL.md: no description" }
    $hidden = $head -match '(?m)^\s+opencode/autoinvoke:\s*false\s*$'
    if ($id -ne $hub -and -not $hidden) { $problems += "skills/${id}/SKILL.md: missing 'opencode/autoinvoke: false' under metadata" }
    if ($id -eq $hub -and $hidden) { $problems += "skills/${id}/SKILL.md: the hub must stay advertised (no autoinvoke: false)" }
    if ((Get-Item $file).Length -gt 5120) { $warnings += "skills/${id}/SKILL.md is over 5 KB" }
    # references/<file>.md named in the text: <skill-id>/references/x.md resolves from skills/, a bare one from this skill.
    $seen = @{}
    foreach ($m in [regex]::Matches($text, '(?<![\w./-])(?:([a-z0-9-]+)/)?references/([A-Za-z0-9._-]+\.md)')) {
        $owner = if ($m.Groups[1].Success) { $m.Groups[1].Value } else { $id }
        if ($m.Groups[1].Success -and $ids -notcontains $owner) { continue }
        $rel = "$owner/references/$($m.Groups[2].Value)"
        if ($seen.ContainsKey($rel)) { continue }
        $seen[$rel] = $true
        if (-not (Test-Path (Join-Path $skillsRoot $rel))) { $warnings += "skills/${id}/SKILL.md names skills/$rel, which does not exist yet" }
    }
    $refs = Join-Path $dir.FullName "references"
    if (Test-Path $refs) {
        foreach ($ref in Get-ChildItem $refs -File -Filter *.md) {
            if ($ref.Length -gt 8192) { $warnings += "skills/${id}/references/$($ref.Name) is over 8 KB" }
        }
    }
}
# The hub is the only advertised skill: a hidden skill it does not name is unreachable.
$hubFile = Join-Path $skillsRoot "$hub/SKILL.md"
if (-not (Test-Path $hubFile)) {
    $problems += "skills/${hub}: missing"
} else {
    $hubText = Read-Text $hubFile
    foreach ($id in $ids | Where-Object { $_ -ne $hub }) {
        if ($hubText -notmatch "(?<![A-Za-z0-9-])$([regex]::Escape($id))(?![A-Za-z0-9-])") { $problems += "$hub does not name '$id' (unreachable)" }
    }
    $named = [regex]::Matches($hubText, '(?<![A-Za-z0-9-])blender-[a-z0-9]+(?:-[a-z0-9]+)*') | ForEach-Object Value | Sort-Object -Unique
    foreach ($id in $named | Where-Object { $ids -notcontains $_ -and $notSkills -notcontains $_ }) {
        $problems += "$hub names '$id', which is not a skill of this repo"
    }
}
foreach ($w in $warnings) { Write-Warning $w }
if ($problems) { throw ("Check failed:`n  " + ($problems -join "`n  ")) }
"checked the agent and $($skillDirs.Count) skills ($($warnings.Count) warnings)"
if ($Check) { return }

# 2. Agent.
"install into $Target$(if ($dry) { ' (dry run)' })"
Invoke-Step "copy agents/blender.md -> $agentDest" {
    New-Item -ItemType Directory -Force -Path (Split-Path $agentDest -Parent) | Out-Null
    Copy-Item $agentFile $agentDest -Force
}

# 3. Skills: replace, never merge. A real folder that is not ours (no autoinvoke marker: an older copy) is backed up first.
Invoke-Step "ensure $skillsDest" { New-Item -ItemType Directory -Force -Path $skillsDest | Out-Null }
foreach ($name in $retired) {
    $path = Join-Path $skillsDest $name
    if (Test-Path $path) { Invoke-Step "remove retired skill $name" { Remove-Folder $path } }
}
foreach ($dir in $skillDirs) {
    $path = Join-Path $skillsDest $dir.Name
    $source = $dir.FullName
    if (Test-Path $path) {
        $old = Join-Path $path "SKILL.md"
        $isOurs = (Test-Junction $path) -or $dir.Name -eq $hub -or
            ((Test-Path $old) -and (Read-Text $old) -match '(?m)^\s+opencode/autoinvoke:\s*false\s*$')
        if (-not $isOurs) {
            $backup = Join-Path $Target "backups/blender-dev-agents-$stamp/$($dir.Name)"
            Invoke-Step "back up old $path -> $backup" {
                New-Item -ItemType Directory -Force -Path (Split-Path $backup -Parent) | Out-Null
                Copy-Item $path $backup -Recurse
            }
        }
        Invoke-Step "remove old $path$(if (Test-Junction $path) { ' (junction only)' })" { Remove-Folder $path }
    }
    if ($Link) {
        Invoke-Step "link $path -> $source" { New-Item -ItemType Junction -Path $path -Target $source | Out-Null }
    } else {
        Invoke-Step "copy skills/$($dir.Name) -> $path" { Copy-Item $source $path -Recurse }
    }
}

# 4. Transcripts: outside skills/, so they are never sampled as skill files.
if (Test-Path $transcripts -PathType Container) {
    if (Test-Path $transcriptsDest) { Invoke-Step "remove old $transcriptsDest" { Remove-Folder $transcriptsDest } }
    $count = @(Get-ChildItem $transcripts -File -Filter *.md).Count
    Invoke-Step "copy transcripts ($count files) -> $transcriptsDest" { Copy-Item $transcripts $transcriptsDest -Recurse }
} else {
    "no transcripts/ folder: the agent works without them. To fetch them (needs the .venv, see tools/README.md):"
    "  .venv\Scripts\python.exe tools\fetch_transcripts.py   then run ./install.ps1 again"
}

# 5. Environment, warnings only.
$exe = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
if (-not (Test-Path $exe)) { Write-Warning "Blender not found at ${exe}: set BLENDER_EXE; the agent can still teach." }
# Read only: this file holds the owner's secrets, it is never written.
$config = @("opencode.jsonc", "opencode.json") | ForEach-Object { Join-Path $Target $_ } | Where-Object { Test-Path $_ }
$hasMcp = $config | Where-Object { [IO.File]::ReadAllText($_) -match '"blender"\s*:' }
if (-not $hasMcp) { Write-Warning "no server named 'blender' in the OpenCode config: add the Blender MCP (pip install blender-mcp) for live work; headless still works." }

# 6. Done.
"$(if ($dry) { 'dry run: nothing changed. would install' } else { 'installed' }) the agent and $($skillDirs.Count) skills ($(if ($Link) { 'links' } else { 'copies' }))"
'next: pick "blender" in the agent list'
