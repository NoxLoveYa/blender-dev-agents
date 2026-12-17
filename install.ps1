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
Removes what this script installed (the agent, the skills of this repo, the transcripts) and restores the copies it backed up.
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    # Make each skill a junction to this checkout instead of a copy.
    [switch] $Link,
    # Only check the agent and skill files; install nothing.
    [switch] $Check,
    # Remove the agent, the skills of this repo and the transcripts from the target; restore the backups.
    [switch] $Uninstall,
    # The OpenCode config folder to install into (relative and ~ paths are resolved against the current location).
    [string] $Target = (Join-Path $HOME ".config/opencode")
)
$ErrorActionPreference = "Stop"
# One absolute path for every cmdlet and every .NET call (they resolve a relative path differently).
$Target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Target)
$root = $PSScriptRoot
$agentFile = Join-Path $root "agents/blender.md"
$skillsRoot = Join-Path $root "skills"
$transcripts = Join-Path $root "transcripts"
$hub = "blender-hub"
# Skills of this repo that other agents already used before it existed: they stay advertised (no autoinvoke: false).
$advertised = @($hub, "lowpoly-character", "blender-character-pipeline", "character-to-godot", "character-to-roblox")
# Skills an older version of this repo shipped and no longer does: removed on install.
$retired = @()
# blender-* words that are not skill IDs (repo, folder and tool names); other packs' IDs are not checked either.
$notSkills = @("blender-dev-agents", "blender-transcripts", "blender-mcp", "blender-model-brief")
# Ownership: every skill of this repo carries `blender-dev-agents: true` under metadata, in the frontmatter only.
# `opencode/autoinvoke: false` is a generic OpenCode key and proves nothing: a skill with only that is not ours
# (it is backed up, which costs nothing).
$markerRx = '(?m)^[ \t]+blender-dev-agents:[ \t]*true[ \t]*$'
$hiddenRx = '(?m)^[ \t]+opencode/autoinvoke:[ \t]*false[ \t]*$'
# Marker file inside the installed transcripts folder: only a folder holding it is deleted by this script.
$transcriptsMarker = ".blender-dev-agents"
# SHA256 of older agents/blender.md versions this script installed (kept as ours; add the hash before changing the file).
$knownAgentHashes = @()
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
# -WhatIf is read once and cleared: Invoke-Step decides, and the cmdlets used for reading stay quiet.
$dry = [bool] $WhatIfPreference
$WhatIfPreference = $false

function Read-Text([string] $path) { [IO.File]::ReadAllText($path).Replace("`r`n", "`n") }
function Get-Frontmatter([string] $text) {
    $m = [regex]::Match($text, '(?s)^---\n(.*?)\n---(\n|$)')
    if ($m.Success) { $m.Groups[1].Value } else { $null }
}
# True when the path exists, a broken junction included (Test-Path says no to those).
function Test-Entry([string] $path) { $null -ne (Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue) }
function Test-Junction([string] $path) {
    [bool]((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)
}
# A junction is removed as a junction, so the folder it points to survives.
function Remove-Folder([string] $path) {
    if (Test-Junction $path) { (Get-Item -LiteralPath $path -Force).Delete() } else { Remove-Item -LiteralPath $path -Recurse -Force }
}
# .NET copy: Copy-Item treats [ and ] in -Destination as wildcards.
function Copy-Tree([string] $src, [string] $dst) {
    [void][IO.Directory]::CreateDirectory($dst)
    foreach ($f in [IO.Directory]::GetFiles($src)) { [IO.File]::Copy($f, [IO.Path]::Combine($dst, [IO.Path]::GetFileName($f)), $true) }
    foreach ($d in [IO.Directory]::GetDirectories($src)) { Copy-Tree $d ([IO.Path]::Combine($dst, [IO.Path]::GetFileName($d))) }
}
function Copy-One([string] $src, [string] $dst) {
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
    [IO.File]::Copy($src, $dst, $true)
}
# Moves a file, folder or junction (the junction itself, not its target). One rename on one volume, so it is whole or
# not done; a failure throws before anything is deleted.
function Move-Entry([string] $src, [string] $dst) {
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
    if ([IO.Directory]::Exists($src)) { [IO.Directory]::Move($src, $dst) } else { [IO.File]::Move($src, $dst) }
}
function Get-JunctionTarget([string] $path) {
    $t = @((Get-Item -LiteralPath $path -Force).Target)[0]
    if ($t) { ($t -replace '^\\\?\?\\', '') }
}
function Get-Hash([string] $path) { (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash }
# Runs the action, or only says what it would do under -WhatIf.
function Invoke-Step([string] $message, [scriptblock] $action) {
    if ($dry) { "  would $message" } else { & $action; "  $message" }
}
# A skill entry is ours when it is a junction to this repo's skills/<id>, or a folder whose SKILL.md frontmatter
# carries the marker. Anything else (another skill of the same name, a user's own junction) is not ours.
function Test-OurSkill([string] $path, [string] $id) {
    if (Test-Junction $path) {
        $t = Get-JunctionTarget $path
        if (-not $t) { return $false }
        $want = [IO.Path]::GetFullPath([IO.Path]::Combine($skillsRoot, $id)).TrimEnd('\')
        return [string]::Equals([IO.Path]::GetFullPath($t).TrimEnd('\'), $want, [StringComparison]::OrdinalIgnoreCase)
    }
    $file = [IO.Path]::Combine($path, "SKILL.md")
    if (-not [IO.File]::Exists($file)) { return $false }
    $head = Get-Frontmatter (Read-Text $file)
    [bool]($head -and ($head -match $markerRx))
}
# The agent file is ours when it equals the repo's copy or a known older version; an edited copy is the user's.
function Test-OurAgent([string] $path) {
    $h = Get-Hash $path
    ($h -eq (Get-Hash $agentFile)) -or ($knownAgentHashes -contains $h)
}
# The installed transcripts folder is ours only when it holds the marker file this script drops in it.
function Test-OurTranscripts([string] $path) {
    (-not (Test-Junction $path)) -and [IO.File]::Exists([IO.Path]::Combine($path, $transcriptsMarker))
}
function Get-BackupDirs {
    $b = [IO.Path]::Combine($Target, "backups")
    if (-not [IO.Directory]::Exists($b)) { return @() }
    @(Get-ChildItem -LiteralPath $b -Directory -Filter "blender-dev-agents-*" | Sort-Object Name -Descending)
}
# The newest backup of a skill (or of the agent file, or of the transcripts) made by an earlier install.
function Find-Backup([string] $relative) {
    foreach ($d in Get-BackupDirs) {
        $p = [IO.Path]::Combine($d.FullName, $relative)
        if (Test-Entry $p) { return $p }
    }
    $null
}
# A one-line description must be valid YAML: an unquoted value may not hold ': ' or ' #'.
function Test-DescriptionYaml([string] $head, [string] $label, [ref] $problems) {
    $m = [regex]::Match($head, '(?m)^description:[ \t]*(.*)$')
    if (-not $m.Success -or $m.Groups[1].Value.Trim() -eq "") { $problems.Value += "${label}: no description"; return }
    $v = $m.Groups[1].Value.Trim()
    if ($v -match '^[|>]') { return }
    if ($v.StartsWith('"')) {
        if ($v -notmatch '^"(?:[^"\\]|\\.)*"$') { $problems.Value += "${label}: description has a bad double-quoted string (unescaped quote?)" }
    } elseif ($v.StartsWith("'")) {
        if ($v -notmatch "^'(?:[^']|'')*'$") { $problems.Value += "${label}: description has a bad single-quoted string" }
    } elseif ($v -match ': |:$| #|^[\[{&*!%@`]') {
        $problems.Value += "${label}: unquoted description holds ': ' or ' #' or starts with a YAML indicator (invalid YAML): put it in double quotes"
    }
}
# Text of the top-level `mcp` object of an OpenCode config (JSON with comments), or $null.
function Get-McpBlock([string] $text) {
    $m = [regex]::Match($text, '"mcp"\s*:\s*\{')
    if (-not $m.Success) { return $null }
    $depth = 0; $i = $m.Index + $m.Length - 1; $start = $i; $inStr = $false
    for (; $i -lt $text.Length; $i++) {
        $c = $text[$i]
        if ($inStr) { if ($c -eq '\') { $i++ } elseif ($c -eq '"') { $inStr = $false }; continue }
        if ($c -eq '"') { $inStr = $true }
        elseif ($c -eq '/' -and $i + 1 -lt $text.Length -and $text[$i + 1] -eq '/') { $n = $text.IndexOf("`n", $i); if ($n -lt 0) { break }; $i = $n }
        elseif ($c -eq '/' -and $i + 1 -lt $text.Length -and $text[$i + 1] -eq '*') { $n = $text.IndexOf("*/", $i + 2); if ($n -lt 0) { break }; $i = $n + 1 }
        elseif ($c -eq '{') { $depth++ }
        elseif ($c -eq '}') { $depth--; if ($depth -eq 0) { return $text.Substring($start, $i - $start + 1) } }
    }
    $text.Substring($start)
}

$skillDirs = @(Get-ChildItem -LiteralPath $skillsRoot -Directory)
$agentDest = [IO.Path]::Combine($Target, "agents", "blender.md")
$skillsDest = [IO.Path]::Combine($Target, "skills")
$transcriptsDest = [IO.Path]::Combine($Target, "blender-transcripts")

if ($Uninstall) {
    "uninstall from $Target$(if ($dry) { ' (dry run)' })"
    if (Test-Path -LiteralPath $agentDest) {
        if (Test-OurAgent $agentDest) {
            Invoke-Step "remove $agentDest" { Remove-Item -LiteralPath $agentDest -Force }
            # A backup is moved back, so each one is restored once.
            $old = Find-Backup "agents/blender.md"
            if ($old) { Invoke-Step "restore $old -> $agentDest" { Move-Entry $old $agentDest } }
        } else {
            Write-Warning "kept ${agentDest}: it is not the one this repo installed (edited, or an older version)"
        }
    }
    foreach ($name in @($skillDirs | ForEach-Object Name) + $retired) {
        $path = [IO.Path]::Combine($skillsDest, $name)
        if (-not (Test-Entry $path)) { continue }
        if (-not (Test-OurSkill $path $name)) { Write-Warning "kept ${path}: it is not a skill of this repo (no blender-dev-agents marker in its frontmatter, or a junction to somewhere else)"; continue }
        Invoke-Step "remove skill $name" { Remove-Folder $path }
        $old = Find-Backup $name
        if ($old) { Invoke-Step "restore $old -> $path" { Move-Entry $old $path } }
    }
    if (Test-Entry $transcriptsDest) {
        if (Test-OurTranscripts $transcriptsDest) {
            Invoke-Step "remove $transcriptsDest" { Remove-Folder $transcriptsDest }
            $old = Find-Backup "blender-transcripts"
            if ($old) { Invoke-Step "restore $old -> $transcriptsDest" { Move-Entry $old $transcriptsDest } }
        } else {
            Write-Warning "kept ${transcriptsDest}: it has no $transcriptsMarker marker, so this script did not install it"
        }
    }
    if ((Get-BackupDirs).Count) { "kept $([IO.Path]::Combine($Target, 'backups')) (older copies this install replaced); delete it by hand when you no longer need them" }
    return
}

# 1. Check (always).
$problems = @()
$warnings = @()
$agentText = Read-Text $agentFile
$agentHead = Get-Frontmatter $agentText
foreach ($field in "description", "mode", "model") {
    if (-not $agentHead -or $agentHead -notmatch "(?m)^${field}:[ \t]*\S") { $problems += "agents/blender.md: no '${field}:' in its frontmatter" }
}
if ($agentHead) { Test-DescriptionYaml $agentHead "agents/blender.md" ([ref] $problems) }
if ((Get-Item -LiteralPath $agentFile).Length -gt 5120) { $warnings += "agents/blender.md is over 5 KB" }

$ids = @($skillDirs | ForEach-Object Name)
foreach ($dir in $skillDirs) {
    $id = $dir.Name
    $file = Join-Path $dir.FullName "SKILL.md"
    if (-not (Test-Path -LiteralPath $file)) { $problems += "skills/${id}: no SKILL.md"; continue }
    $text = Read-Text $file
    $head = Get-Frontmatter $text
    if (-not $head) { $problems += "skills/${id}/SKILL.md: no frontmatter"; continue }
    $name = [regex]::Match($head, '(?m)^name:[ \t]*"?([^"\n]*?)"?[ \t]*$').Groups[1].Value
    if ($name -ne $id) { $problems += "skills/${id}/SKILL.md: name is '$name', not '$id'" }
    Test-DescriptionYaml $head "skills/${id}/SKILL.md" ([ref] $problems)
    if ($head -notmatch $markerRx) { $problems += "skills/${id}/SKILL.md: missing 'blender-dev-agents: true' under metadata (the installer's ownership marker)" }
    $hidden = $head -match $hiddenRx
    if ($advertised -notcontains $id -and -not $hidden) { $problems += "skills/${id}/SKILL.md: missing 'opencode/autoinvoke: false' under metadata" }
    if ($advertised -contains $id -and $hidden) { $problems += "skills/${id}/SKILL.md: must stay advertised (no autoinvoke: false): the hub and the four skills other agents already use" }
    if ((Get-Item -LiteralPath $file).Length -gt 5120) { $warnings += "skills/${id}/SKILL.md is over 5 KB" }
    # references/<file>.md named in the text: <skill-id>/references/x.md resolves from skills/, a bare one from this skill.
    $seen = @{}
    foreach ($m in [regex]::Matches($text, '(?<![\w./-])(?:([a-z0-9-]+)/)?references/([A-Za-z0-9._-]+\.md)')) {
        $owner = if ($m.Groups[1].Success) { $m.Groups[1].Value } else { $id }
        if ($m.Groups[1].Success -and $ids -notcontains $owner) { continue }
        $rel = "$owner/references/$($m.Groups[2].Value)"
        if ($seen.ContainsKey($rel)) { continue }
        $seen[$rel] = $true
        if (-not (Test-Path -LiteralPath (Join-Path $skillsRoot $rel))) { $warnings += "skills/${id}/SKILL.md names skills/$rel, which does not exist yet" }
    }
    $refs = Join-Path $dir.FullName "references"
    if (Test-Path -LiteralPath $refs) {
        foreach ($ref in Get-ChildItem -LiteralPath $refs -File -Filter *.md) {
            if ($ref.Length -gt 8192) { $warnings += "skills/${id}/references/$($ref.Name) is over 8 KB" }
        }
    }
}
# The hub routes to every skill: one it does not name is unreachable for the hidden ones.
$hubFile = Join-Path $skillsRoot "$hub/SKILL.md"
if (-not (Test-Path -LiteralPath $hubFile)) {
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
"checked the agent and $($skillDirs.Count) skills ($($warnings.Count) warnings, advertised: $($advertised -join ', '))"
if ($Check) { return }

# 2. Agent: an agent named blender that is not ours is backed up first.
"install into $Target$(if ($dry) { ' (dry run)' })"
$backupRoot = [IO.Path]::Combine($Target, "backups", "blender-dev-agents-$stamp")
if ((Test-Path -LiteralPath $agentDest) -and -not (Test-OurAgent $agentDest)) {
    $backup = [IO.Path]::Combine($backupRoot, "agents", "blender.md")
    Invoke-Step "back up old $agentDest -> $backup" { Move-Entry $agentDest $backup }
}
Invoke-Step "copy agents/blender.md -> $agentDest" { Copy-One $agentFile $agentDest }

# 3. Skills: replace, never merge. An entry that is not ours (no marker: another skill of the same name, or a junction
# somewhere else) is moved to the backup first; if the move fails the script stops with that entry untouched.
# A copy of ours that was edited in place is replaced without a backup: edit the repo, not the installed copy.
Invoke-Step "ensure $skillsDest" { [void][IO.Directory]::CreateDirectory($skillsDest) }
foreach ($name in $retired) {
    $path = [IO.Path]::Combine($skillsDest, $name)
    if ((Test-Entry $path) -and (Test-OurSkill $path $name)) { Invoke-Step "remove retired skill $name" { Remove-Folder $path } }
}
foreach ($dir in $skillDirs) {
    $path = [IO.Path]::Combine($skillsDest, $dir.Name)
    $source = $dir.FullName
    if (Test-Entry $path) {
        if (Test-OurSkill $path $dir.Name) {
            Invoke-Step "remove old $path$(if (Test-Junction $path) { ' (junction only)' })" { Remove-Folder $path }
        } else {
            $backup = [IO.Path]::Combine($backupRoot, $dir.Name)
            if (Test-Junction $path) { Write-Warning "${path} is a junction to $(Get-JunctionTarget $path), not to this repo: the junction is moved to the backup" }
            Invoke-Step "back up old $path -> $backup" { Move-Entry $path $backup }
        }
    }
    if ($Link) {
        Invoke-Step "link $path -> $source" { New-Item -ItemType Junction -Path $path -Target $source | Out-Null }
    } else {
        Invoke-Step "copy skills/$($dir.Name) -> $path" { Copy-Tree $source $path }
    }
}

# 4. Transcripts: outside skills/, so they are never sampled as skill files.
if (Test-Path -LiteralPath $transcripts -PathType Container) {
    if (Test-Entry $transcriptsDest) {
        if (Test-OurTranscripts $transcriptsDest) {
            Invoke-Step "remove old $transcriptsDest" { Remove-Folder $transcriptsDest }
        } else {
            $backup = [IO.Path]::Combine($backupRoot, "blender-transcripts")
            Invoke-Step "back up old $transcriptsDest -> $backup" { Move-Entry $transcriptsDest $backup }
        }
    }
    $count = @(Get-ChildItem -LiteralPath $transcripts -File -Filter *.md).Count
    Invoke-Step "copy transcripts ($count files) -> $transcriptsDest" {
        Copy-Tree $transcripts $transcriptsDest
        [IO.File]::WriteAllText([IO.Path]::Combine($transcriptsDest, $transcriptsMarker), "installed by blender-dev-agents install.ps1`n")
    }
} else {
    "no transcripts/ folder: the agent works without them. To fetch them (needs the .venv, see tools/README.md):"
    "  .venv\Scripts\python.exe tools\fetch_transcripts.py   then run ./install.ps1 again"
}

# 5. Environment, warnings only.
$exe = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
if (-not (Test-Path -LiteralPath $exe)) { Write-Warning "Blender not found at ${exe}: set BLENDER_EXE; the agent can still teach." }
# Read only: this file holds the owner's secrets, it is never written. Only the `mcp` block counts (an agent named blender does not).
$config = @("opencode.jsonc", "opencode.json") | ForEach-Object { [IO.Path]::Combine($Target, $_) } | Where-Object { Test-Path -LiteralPath $_ }
$hasMcp = $config | Where-Object { $block = Get-McpBlock ([IO.File]::ReadAllText($_)); $block -and $block -match '"blender[^"]*"\s*:' }
if (-not $hasMcp) { Write-Warning "no Blender server in the 'mcp' block of the OpenCode config: add the Blender MCP (pip install blender-mcp) for live work; headless still works." }

# 6. Done.
"$(if ($dry) { 'dry run: nothing changed. would install' } else { 'installed' }) the agent and $($skillDirs.Count) skills ($(if ($Link) { 'links' } else { 'copies' }))"
'next: pick "blender" in the agent list'
