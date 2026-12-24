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
if ($Check -and $Uninstall) { throw "-Check and -Uninstall do not go together. Nothing was changed." }
# One absolute path for every cmdlet and every .NET call (they resolve a relative path differently).
$Target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Target)
$root = $PSScriptRoot
$agentFile = Join-Path $root "agents/blender.md"
$skillsRoot = Join-Path $root "skills"
$transcripts = Join-Path $root "transcripts"
$hub = "blender-hub"
# The hub, and the skill other agents already used before this repo existed: they stay advertised (no autoinvoke: false).
$advertised = @($hub, "blender-character-pipeline")
# Skills an older version of this repo shipped and no longer does: removed on install.
$retired = @("character-to-godot", "character-to-roblox", "lowpoly-character", "blender-style-lexicon", "blender-style-retro",
    "blender-style-lowpoly", "blender-style-toon", "blender-style-stylized", "blender-style-realistic")
# blender-* words that are not skill IDs (repo, folder and tool names); other packs' IDs are not checked either.
$notSkills = @("blender-dev-agents", "blender-transcripts", "blender-model-brief")
# Ownership: every skill of this repo carries `blender-dev-agents: true` under metadata, in the frontmatter only.
# `opencode/autoinvoke: false` is a generic OpenCode key and proves nothing: a skill with only that is not ours
# (it is backed up, which costs nothing).
$hiddenRx = '(?m)^[ \t]+opencode/autoinvoke:[ \t]*false[ \t]*$'
# Marker file inside the installed transcripts folder: only a folder holding it is deleted by this script.
$transcriptsMarker = ".blender-dev-agents"
# SHA256 (of the UTF-8 text with LF line endings) of every committed version of agents/blender.md before the current
# one: an agent file equal to one of them is an earlier install of ours, not the user's. Add the old hash before you
# change the file (`git show <commit>:agents/blender.md`).
$knownAgentHashes = @'
D1DB694DFEBC81A38990B2744FEF92AD43E3683068EDC876EDA499848C7B7763 # 7db3caa
1F4C3FF8248BA0A51EF16EFFC4609CA0CF904DFD1AAF8A1708BEEA190F946A2E # bbe0fa0
618BFC06283B632F0B0E057977A4D13310143B30DD9B55F0CDE615B1C5C6044B # d740611
31AA3DBE9CEBBC6A13DF41DFFC96FA7BCD6543BD12FDD70258DE6D1359FE04E2 # d589e13
3984513568017AC7E40BD220EA7844C62966438AB67F1407DCC55F0BF74134DF # 6687222
230B67E1D691021B08118B2ADEE9F205BAD60CAD37049F0463A8759A00900B63 # f3616c7
836D54E3CCD281765B406B3EA8B7B3E70E1A3C90894EBF64334F365BAEB177D5 # b82496f
25F06510EA2C3638FFEFD6C90858984604A2E81114F01E3E9B525EAF5EB341BB # 8302413
EAF28027ACA75E5D6C707B54B3EA692B69694C38D47513BD29E75D1B06D05846 # bbc0b56
0B958E77D658120FCE16FA519E87280B3B07410B87456516037A57D875ECC18A # 7ba5ab1
D70EC331E8B08A59194465B074AEE28EFF376D1EC8A4A9A93936C5163EEAF6FD # 05ed665
DCBA05F7EF93485259FC5EB7DAA13B5B76865D30AA9AF3821BCC7DDAC31DC861 # 2d76414
027C9A2804EBF8DB10B16627445118BF860346ECE4CE45063F63BB31FB7EC2BA # 8cc0ea1
A0894C7E68D5563CC9EEB3484D4448F3C988B332C6BBC73683AD4C15D76EEC2B # 5394907
ED46165747271D462B86216F65DEE48BF16F9F8A099CB4077E84E01692831B15 # f481c32
1F6F9D1A358666A3E80662969D417442E54302455F06BEB4D4FAFFBB70949117 # deba295
9E8D35EF8E2D0EDE1DF5BF3EF18C8A8E79B21132D2B1A2190ED8CC8F91A21AC7 # e922729
'@
# The same for skills/<id>/SKILL.md from before the ownership marker (commits up to f19b94c): those installs carry no
# marker, so a skill whose SKILL.md equals one of these is ours. Later versions are recognised by the marker.
$knownSkillHashes = @'
18377D679D84689707BB7AD15E3A27505C63375FB47AD714B804994289F4A16B # f19b94c
C0AA3394924A96113E536B069D995FE7293865FC17D0D6073B2682142D431F1F # f19b94c
05FCBC14EA4B15969BC350D76FDCCBDBCA42A1499E5F9A00C787309391A11628 # f19b94c
C7F23BC2887A12213F876408EB9540D9AD745D03A9AE3E5AB8951F885E9E42F2 # f19b94c
DB0B9E2DA44745E482969ACBAF3ACAFE4288CE512C598A27CCCEE3EBBF2962F2 # f19b94c
6EF6F8CD9EA795D346D8B0AA0387982E19F8BC3B112A1A3C5062B85C2BB22ECF # f19b94c
211E070AEE458C1D2C4F46F1EA1C13B2EEF4E11487D938C1ED78B578790E9081 # f19b94c
9FBD12D777B2524D98A2973932C69D1AF6F5167BB58F066265210CCB514AC98F # f19b94c
152AFB1A6E0E7185B6C0EC7C6226B758E135B2ADCD8367C46369952A92071C37 # f19b94c
A0D670D0C3DFBD4F09483C96037474C701BEB9B86778BC5B9F82503C6AE98603 # f19b94c
F348B7983B0BB8B91921002F31693CE7A51BEE00C80DCE05AA2F0FB954730B35 # f19b94c
0495A9BABDE40074F0F0E61EBC17A8063CD900DD7B5A4E3CC72A3CDA9C576190 # f19b94c
AA305A0E85814B41CD019EFF5660395C2215D7EB4123B24FB1107C030A4529E3 # f19b94c
CCB69FB9B11696EAFC78E0BC2FA532B5AC4DB841C5E462FB6E52D960DEAF8DF7 # f19b94c
BC1219B39629C8D3BAE654C719C4B451673C29939BF38E6D5FDC5534AF526CEF # f19b94c
5EFE539B29CCA9DF1DF65806A3F53B0F7F5C822066BE80E6D0235037635631B8 # f19b94c
657C11813A929FEC5DC64E3D31EF66E6E204CC0F850E00178453A16798B36F37 # f19b94c
C6766F910E9680340DCCB85FC3361FA56AFA5D5A19EFF34F1E8815D0EB15C27F # f19b94c
E0DF6B7F0EBCFC39DAB9A32D6CF521B54A0788B72ED95C8C68E4245AD9618C33 # f19b94c
99B4B88D068FF0662006B90D40C1A405C1419F219830F248A77FC4E349F17FBF # f19b94c
A008159BE4B2DAA102E980D7E6D97E11D9114141D0E36CE688F7D007464D5DE9 # f19b94c
D3073E176C6CAFFB437C2C98312A8EA2924DFD83EF3A073A7746D3B5B6E51245 # f19b94c
BD7B685F70BAC339F45BE200FEBB1053E2B7B9CBE240357DF9A0C843348B0AC5 # f19b94c
A180955516D98803EE7BD2BB1F0AB0EFB8732F452CB80B2EEE6AC061F04355EE # f19b94c
09A091BA3DF255DB199D01AC4F23A160A2F4969E93D4C9D627B1F65D562D3E18 # f19b94c
1C029D34522E3282B0001742D3E77B23C79F16D164A2556BB1B14D04D4E628E0 # f19b94c
D2077F54423D0581F6FC7FE8E4693A29E2419E11E8610DF55C83EF94517D9581 # f19b94c
81B25D973AFD043B3DD2416120C88987BF8AE3B7056A52BF70929DC189BC0E38 # f19b94c
C84037E1B8737F473EC89E897219517A818A2012E71B66C33418EB6961360293 # f19b94c
D491932530AFB7D56A87A8396D4C1A16666A556D79740A1148A8597366FBD169 # bbe0fa0
50B1FE48BCAAA7289ECA0607B5671D7A3FF6D41AA237DA980F6178077B8D78C0 # bbe0fa0
4DF3BD843C3EB0B11B1147818E04E3836921FABD65FC61BD3E4E395C8D2BC259 # bbe0fa0
9573FA8B5999CBB700BEA4290D532333F0CF245B6011E6BBF8AF1237A8CF5BFC # bbe0fa0
2E07FA31C33B9B3AC04B02729CDE7C92A846E71796059055CB188720F4EE2AE3 # d740611
A7D62363C91853455F8AD1DDCC9EEC984DCEC36F43AFA568A9BA80830E9471EA # d740611
80543B437D3489823C1133FB7F76FD4F4CA5607E3DC3ED48E2181BA9C0732CC9 # d740611
412A9AE81C024169F6A0CA38EACEECBA3907052713D0CE6C0555ED0527C3793F # d740611
7EBC1B3337DB9862A2A12A7459EDCA7F032092D7D7E5E4B9D0B152EC98D820FB # d740611
1C636314F5E789E0D602EF371F4D9ABED9BAC4EDDF5F0E663C5EF3D5CD058808 # d740611
3E00C12BA6B8B0087F8D330DCB319ECB7D085491E380495F9C33529089DC45F1 # d740611
4B8EE7B388810302C9BE377842244D28096AE2A6F668C2F749EAE1B8C64F78B2 # d740611
A23E53B8AB6F99B4D7214C4A639AA8264AD544A657570A10BA78BD1435971D66 # d740611
2F656E080BF59AF0FB4FBF49DE18B90BF417A9BCC145646B2E0024A4A4BD7BC4 # d740611
3BCCDBA6145BDA72D006674A9DD5166E11E9095D7568B87EBA40F316454A4B70 # d740611
6D84C289E2F3628DB0A53A4B15D728C901BD6059CEE3807D5D09C73C15F0B194 # d740611
B514A74B0755FB8FB92FC3B4BEE8271A20B3AE20E135FA4A835003C1B62DF951 # d740611
C351C07ADB7B18E77C30855686163DF433A3F5531EB7B947744C19C2E4D46DE9 # d740611
82C441AC6D0027682E204C75035BAC004B597E8640759B9B8349FFEB88BEF663 # d740611
017B09E80E66CDA4BC768010BD8F6105C7146915294900543F34D2BC6756F6F9 # d740611
D8CFB7CC082B4DAE7AD94A7A1272FC9385230A9B743E1F5877F1EB0BE9C9F936 # d740611
F8D7E84580D6BF5BAB2D6EE75CB34E855CA30BC6B1B9EE132ED667E31840C2DA # d740611
22A9AF7D3B783247BF2CA876CB0B322CD1E2CB70E9744B1341E2521475201F60 # d740611
AE888AC8C4361A529610F17595391054135D5398B3CEFB9519C139849B11EE0E # d740611
BF0415BE35DABD2F5E9D54F030BFC60B92A32A16CACB768536B92A93830AB8BA # d740611
4158BB2AED7071EE8B74F5F4DAB2E49DF83FDDDF1EEDA971EF08493A17771FD8 # d740611
'@
$knownAgentHashes = @($knownAgentHashes -split '\r?\n' | ForEach-Object { ($_ -replace '#.*', '').Trim() } | Where-Object { $_ })
$knownSkillHashes = @($knownSkillHashes -split '\r?\n' | ForEach-Object { ($_ -replace '#.*', '').Trim() } | Where-Object { $_ })
# Files the transcript fetcher writes: <video-id>.md (11 characters), index.md, failures.md.
$transcriptFileRx = '^(?<id>[A-Za-z0-9_-]{11})\.md$|^index\.md$|^failures\.md$'
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
# -WhatIf is read once and cleared: Invoke-Step decides, and the cmdlets used for reading stay quiet.
$dry = [bool] $WhatIfPreference
$WhatIfPreference = $false

function Read-Text([string] $path) { [IO.File]::ReadAllText($path).Replace("`r`n", "`n") }
function Get-Frontmatter([string] $text) {
    # `??` prefers the empty block (`---` straight after `---`); an unclosed block that runs into a code fence of the
    # body is no frontmatter.
    $m = [regex]::Match($text, '(?s)^---\n(?:(.*?)\n)??---[ \t]*(\n|$)')
    if (-not $m.Success -or $m.Groups[1].Value -match '(?m)^[ \t]*```') { return $null }
    $m.Groups[1].Value
}
# True when `blender-dev-agents: true` is a direct child of the top-level metadata: mapping. Only the plain frontmatter this repo
# writes counts: one `key: value` per line, quotes closed on the line. Block texts, flow mappings, deeper nesting and values
# that run on are answered with no, so a foreign skill is never taken for ours.
function Test-Marker([string] $head) {
    $value = '(?:"(?:[^"\\]|\\.)*"|''(?:[^'']|'''')*''|[^\s"''\[\]{}|>&*!%@`#?,-][^\n]*)[ ]*'
    $parent = ""; $indent = ""; $found = $false
    foreach ($line in $head -split '\n') {
        if ($line -match "^([\w.-]+):[ ]*$") { $parent = $Matches[1]; $indent = "" }
        elseif ($line -match "^[\w.-]+:[ ]+$value$") { $parent = "" }
        elseif ($parent -and $line -match "^([ ]+)([\w./-]+):[ ]+($value)$") {
            if ($indent -and $indent -ne $Matches[1]) { return $false }
            $indent = $Matches[1]
            if ($parent -ceq "metadata" -and $Matches[2] -ceq "blender-dev-agents" -and $Matches[3].Trim() -ceq "true") { $found = $true }
        } else { return $false }
    }
    $found
}
function Get-TextHash([string] $path) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes((Read-Text $path)))) -replace '-', '') } finally { $sha.Dispose() }
}
# Real path (every junction followed, 8.3 names expanded) of a path or of its nearest existing parent plus the rest;
# $null when it cannot be resolved (a broken junction).
function Get-FinalPath([string] $path) {
    if (-not ('BdaFs' -as [type])) {
        Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices; using System.Text;
public static class BdaFs {
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern IntPtr CreateFile(string name, uint access, uint share, IntPtr security, uint disposition, uint flags, IntPtr template);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern uint GetFinalPathNameByHandle(IntPtr handle, StringBuilder buffer, uint length, uint flags);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr handle);
    // 0x02000000 = FILE_FLAG_BACKUP_SEMANTICS (opens folders), 3 = OPEN_EXISTING, 7 = share all.
    public static string Final(string path) {
        IntPtr h = CreateFile(path, 0, 7, IntPtr.Zero, 3, 0x02000000, IntPtr.Zero);
        if (h == new IntPtr(-1)) return null;
        try {
            var sb = new StringBuilder(2048);
            uint n = GetFinalPathNameByHandle(h, sb, 2048, 0);
            if (n == 0 || n > 2048) return null;
            string s = sb.ToString();
            if (s.StartsWith(@"\\?\UNC\")) return @"\\" + s.Substring(8);
            return s.StartsWith(@"\\?\") ? s.Substring(4) : s;
        } finally { CloseHandle(h); }
    }
}
'@
    }
    $p = [IO.Path]::GetFullPath($path); $rest = @()
    while (-not (Test-Entry $p)) {
        $up = [IO.Path]::GetDirectoryName($p)
        if (-not $up) { return $null }
        $rest = @([IO.Path]::GetFileName($p)) + $rest
        $p = $up
    }
    $f = [BdaFs]::Final($p)
    if (-not $f) { return $null }
    foreach ($r in $rest) { $f = [IO.Path]::Combine($f, $r) }
    $f
}
function Test-Inside([string] $child, [string] $parent) { "$child\".StartsWith($parent.TrimEnd('\') + "\", [StringComparison]::OrdinalIgnoreCase) }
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
    # A new file takes the place of the old name: writing into the old one would also change every other hard link to it.
    $new = "$dst.new-$([guid]::NewGuid().ToString('N'))"
    try {
        [IO.File]::Copy($src, $new)
        if ([IO.File]::Exists($dst)) { [IO.File]::Delete($dst) }
        [IO.File]::Move($new, $dst)
    } finally { if ([IO.File]::Exists($new)) { [IO.File]::Delete($new) } }
}
# Moves a file, folder or junction (the junction itself, not its target). One rename on one volume, so it is whole or
# not done; a failure throws before anything is deleted.
function Move-Entry([string] $src, [string] $dst) {
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
    # .NET compares the drive letters as written: give it the real folders (the entry itself stays as it is, a junction too).
    foreach ($side in "src", "dst") {
        $p = Get-Variable $side -ValueOnly; $real = Get-FinalPath ([IO.Path]::GetDirectoryName($p))
        if ($real) { Set-Variable $side ([IO.Path]::Combine($real, [IO.Path]::GetFileName($p))) }
    }
    try {
        if ([IO.Directory]::Exists($src)) { [IO.Directory]::Move($src, $dst) } else { [IO.File]::Move($src, $dst) }
    } catch {
        throw "cannot move $src to ${dst} (another drive, or a file in use?): $($_.Exception.Message)"
    }
}
function Remove-Entry([string] $path) {
    if ([IO.File]::Exists($path)) { [IO.File]::Delete($path) } else { Remove-Folder $path }
}
# Puts the backup $old at $path. Ours is renamed aside first, the backup moved in, then ours deleted: if the move
# fails, ours is renamed back and the backup stays where it was, so a rerun finds both.
function Restore-Backup([string] $path, [string] $old) {
    if (-not (Test-Entry $path)) { Move-Entry $old $path; return }
    $aside = "$path.replaced-$stamp"
    Move-Entry $path $aside
    try { Move-Entry $old $path } catch { Move-Entry $aside $path; throw }
    try { Remove-Entry $aside } catch { Write-Warning "restored ${path}, but could not delete the copy of this repo at ${aside}: $($_.Exception.Message)" }
}
function Get-JunctionTarget([string] $path) {
    $t = @((Get-Item -LiteralPath $path -Force).Target)[0]
    if ($t) { ($t -replace '^\\\?\?\\', '') }
}
# Runs the action, or only says what it would do under -WhatIf.
function Invoke-Step([string] $message, [scriptblock] $action) {
    if ($dry) { "  would $message" } else { & $action; "  $message" }
}
# A skill entry is ours when it is a junction to this repo's skills/<id>, or a folder whose SKILL.md frontmatter
# carries the marker. Anything else (another skill of the same name, a user's own junction) is not ours.
function Test-OurSkill([string] $path, [string] $id) {
    $want = [IO.Path]::Combine($skillsRoot, $id)
    if (Test-Junction $path) {
        # Compared by real path (case, 8.3 names, junctions in between); an unresolvable target falls back to the text.
        $a = Get-FinalPath $path; $b = Get-FinalPath $want
        if (-not ($a -and $b)) {
            $t = Get-JunctionTarget $path
            if (-not $t) { return $false }
            $a = [IO.Path]::GetFullPath($t); $b = [IO.Path]::GetFullPath($want)
        }
        return [string]::Equals($a.TrimEnd('\'), $b.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase)
    }
    $file = [IO.Path]::Combine($path, "SKILL.md")
    if (-not [IO.File]::Exists($file)) { return $false }
    $head = Get-Frontmatter (Read-Text $file)
    if ($head -and (Test-Marker $head)) { return $true }
    $knownSkillHashes -contains (Get-TextHash $file)
}
# The agent file is ours when it equals the repo's copy or a committed older version; an edited copy is the user's.
# A link is the user's: hashing or copying would go through it to the file behind.
function Test-OurAgent([string] $path) {
    if (Test-Junction $path) { return $false }
    $h = Get-TextHash $path
    ($h -eq (Get-TextHash $agentFile)) -or ($knownAgentHashes -contains $h)
}
# The installed transcripts folder is ours when it holds the marker file this script drops in it, or (installed before
# the marker) when it holds only what the fetcher writes: <video-id>.md files with their `url:` header line,
# index.md and failures.md.
function Test-OurTranscripts([string] $path) {
    if (Test-Junction $path) { return $false }
    if ([IO.File]::Exists([IO.Path]::Combine($path, $transcriptsMarker))) { return $true }
    $entries = @(Get-ChildItem -LiteralPath $path -Force)
    if (-not $entries.Count) { return $false }
    $videos = 0
    foreach ($e in $entries) {
        if ($e.PSIsContainer) { return $false }
        $m = [regex]::Match($e.Name, $transcriptFileRx)
        if (-not $m.Success) { return $false }
        $lines = @(); $r = [IO.File]::OpenText($e.FullName)
        try { while ($lines.Count -lt 20 -and $null -ne ($l = $r.ReadLine())) { $lines += $l } } finally { $r.Dispose() }
        if ($m.Groups['id'].Success) {
            $videos++
            if ($lines -notcontains "url: https://www.youtube.com/watch?v=$($m.Groups['id'].Value)") { return $false }
        } elseif ($lines[0] -ne $(if ($e.Name -eq "index.md") { "# Transcript index" } else { "# Transcript failures" })) { return $false }
    }
    $videos -gt 0
}
# Where the backups of the entries in $parent go. A backup is one rename, so it must stay on the drive of the entry:
# when $parent is (or lies behind) a junction to another drive, that is a folder next to its real location, else
# <target>/backups. shortcut: a volume mounted on a folder counts as the drive above it; use a drive letter or junction.
function Get-BackupBase([string] $parent) {
    $default = [IO.Path]::Combine($Target, "backups")
    $fd = Get-FinalPath $default; $fp = Get-FinalPath $parent
    if (-not ($fd -and $fp) -or [string]::Equals([IO.Path]::GetPathRoot($fd), [IO.Path]::GetPathRoot($fp), [StringComparison]::OrdinalIgnoreCase)) { return $default }
    $up = [IO.Path]::GetDirectoryName($fp.TrimEnd('\'))
    [IO.Path]::Combine($(if ($up) { $up } else { [IO.Path]::GetPathRoot($fp) }), "blender-dev-agents-backups")
}
function Get-BackupDirs([string] $base) {
    if (-not [IO.Directory]::Exists($base)) { return @() }
    # Only folders this script stamped: not a checkout that happens to be called blender-dev-agents-something, and no junction.
    @(Get-ChildItem -LiteralPath $base -Directory -Filter "blender-dev-agents-*" | Where-Object {
        $_.Name -match '^blender-dev-agents-\d{8}-\d{6}$' -and -not (Test-Junction $_.FullName) -and -not (Test-Inside (Get-FinalPath $root) (Get-FinalPath $_.FullName))
    } | Sort-Object Name -Descending)
}
# The newest backup of a skill (or of the agent file, or of the transcripts) made by an earlier install.
function Find-Backup([string] $relative, [string] $base) {
    foreach ($d in Get-BackupDirs $base) {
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

$skillDirs = @(Get-ChildItem -LiteralPath $skillsRoot -Directory)
$agentDest = [IO.Path]::Combine($Target, "agents", "blender.md")
$skillsDest = [IO.Path]::Combine($Target, "skills")
$transcriptsDest = [IO.Path]::Combine($Target, "blender-transcripts")

# Backup places per parent folder (they differ from <target>/backups only behind a junction to another drive).
$agentBase = Get-BackupBase ([IO.Path]::GetDirectoryName($agentDest))
$skillsBase = Get-BackupBase $skillsDest
$transcriptsBase = Get-BackupBase $Target

# Removes ours at $path; with a backup $old it is replaced by the backup in one safe swap (see Restore-Backup).
function Remove-Ours([string] $path, [string] $label, [string] $old) {
    if (-not $old) { Invoke-Step "remove $label" { Remove-Entry $path }; return }
    if ($dry) { "  would remove $label"; "  would restore $old -> $path"; return }
    Restore-Backup $path $old
    "  removed $label, restored $old"
}

# A target inside this checkout, directly or through a link, would delete the source: stop before any change.
if (-not $Check) {
    $here = Get-FinalPath $root
    foreach ($p in @($Target, [IO.Path]::GetDirectoryName($agentDest), $skillsDest) + $(if ((Test-Entry $transcriptsDest) -and -not (Test-Junction $transcriptsDest)) { $transcriptsDest })) {
        $real = Get-FinalPath $p
        if (-not $real) { throw "cannot resolve ${p} (a broken link?). Nothing was changed." }
        if (Test-Inside $real $here) { throw "${p} lies inside this checkout (${here}): choose another target. Nothing was changed." }
    }
    # Every real folder this script may delete as a whole.
    foreach ($p in @(@($skillDirs.Name) + $retired | ForEach-Object { [IO.Path]::Combine($skillsDest, $_) }) + $transcriptsDest) {
        if ((Test-Entry $p) -and -not (Test-Junction $p) -and (Test-Inside $here (Get-FinalPath $p))) { throw "this checkout lies inside ${p}, which the installer replaces: move the checkout. Nothing was changed." }
    }
}

if ($Uninstall) {
    "uninstall from $Target$(if ($dry) { ' (dry run)' })"
    # A backup is moved back, so each one is restored once. A path that is already gone gets its backup back too
    # (an interrupted earlier uninstall or install leaves the user's copy only in the backups).
    $old = Find-Backup "agents/blender.md" $agentBase
    if (Test-Entry $agentDest) {
        if (Test-OurAgent $agentDest) { Remove-Ours $agentDest "agent $agentDest" $old }
        else { Write-Warning "kept ${agentDest}: it is not the one this repo installed (edited, or an older version)" }
    } elseif ($old) {
        Invoke-Step "restore $old -> $agentDest" { Move-Entry $old $agentDest }
    }
    foreach ($name in @($skillDirs | ForEach-Object Name) + $retired) {
        $path = [IO.Path]::Combine($skillsDest, $name)
        $old = Find-Backup $name $skillsBase
        if (-not (Test-Entry $path)) {
            if ($old) { Invoke-Step "restore $old -> $path" { Move-Entry $old $path } }
            continue
        }
        if (-not (Test-OurSkill $path $name)) { Write-Warning "kept ${path}: it is not a skill of this repo (no blender-dev-agents marker in its frontmatter, or a junction to somewhere else)"; continue }
        Remove-Ours $path "skill $name" $old
    }
    $old = Find-Backup "blender-transcripts" $transcriptsBase
    if (Test-Entry $transcriptsDest) {
        if (Test-OurTranscripts $transcriptsDest) { Remove-Ours $transcriptsDest "transcripts $transcriptsDest" $old }
        else { Write-Warning "kept ${transcriptsDest}: it has no $transcriptsMarker marker, so this script did not install it" }
    } elseif ($old) {
        Invoke-Step "restore $old -> $transcriptsDest" { Move-Entry $old $transcriptsDest }
    }
    foreach ($b in @($agentBase, $skillsBase, $transcriptsBase) | Select-Object -Unique) {
        if ((Get-BackupDirs $b).Count) { "kept $b (older copies this install replaced); delete it by hand when you no longer need them" }
    }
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
    if (-not (Test-Marker $head)) { $problems += "skills/${id}/SKILL.md: missing 'blender-dev-agents: true' under metadata (the installer's ownership marker)" }
    $hidden = $head -match $hiddenRx
    if ($advertised -notcontains $id -and -not $hidden) { $problems += "skills/${id}/SKILL.md: missing 'opencode/autoinvoke: false' under metadata" }
    if ($advertised -contains $id -and $hidden) { $problems += "skills/${id}/SKILL.md: must stay advertised (no autoinvoke: false): the hub and the skill other agents already use" }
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
# Preflight, before any change: every backup place must be on the drive of the entries it takes. Behind a junction to
# another drive that is a folder next to the real location; if that cannot be written, stop here.
foreach ($b in @($agentBase, $skillsBase, $transcriptsBase) | Where-Object { $_ -ne [IO.Path]::Combine($Target, "backups") } | Select-Object -Unique) {
    "  backups for a folder on another drive go to $b"
    if ($dry) { continue }
    $probe = [IO.Path]::Combine([IO.Path]::GetDirectoryName($b), ".bda-probe-$([guid]::NewGuid().ToString('N'))")
    # CreateNew never opens a file that is already there.
    try { [IO.File]::Open($probe, [IO.FileMode]::CreateNew).Dispose(); [IO.File]::Delete($probe) }
    catch { throw "cannot back up: a folder of $Target is a junction to another drive and ${b} (next to its real location) cannot be written: $($_.Exception.Message). Nothing was changed; make that place writable or install into a target on one drive." }
}
$stampName = "blender-dev-agents-$stamp"
if ((Test-Entry $agentDest) -and -not (Test-OurAgent $agentDest)) {
    $backup = [IO.Path]::Combine($agentBase, $stampName, "agents", "blender.md")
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
            $backup = [IO.Path]::Combine($skillsBase, $stampName, $dir.Name)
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
            $backup = [IO.Path]::Combine($transcriptsBase, $stampName, "blender-transcripts")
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
$onPath = Get-Command blender -ErrorAction SilentlyContinue
$exes = @($env:BLENDER_EXE, $(if ($onPath) { $onPath.Source }), "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe", "/Applications/Blender.app/Contents/MacOS/Blender", "/usr/bin/blender") | Where-Object { $_ }
if ($env:BLENDER_EXE -and -not (Test-Path -LiteralPath $env:BLENDER_EXE)) { Write-Warning "BLENDER_EXE points to $($env:BLENDER_EXE), which does not exist." }
elseif (-not ($exes | Where-Object { Test-Path -LiteralPath $_ })) { Write-Warning "Blender not found (BLENDER_EXE, PATH and the default install paths were tried): set BLENDER_EXE; the agent can still teach." }

# 6. Done.
"$(if ($dry) { 'dry run: nothing changed. would install' } else { 'installed' }) the agent and $($skillDirs.Count) skills ($(if ($Link) { 'links' } else { 'copies' }))"
'next: pick "blender" in the agent list'
