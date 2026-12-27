<#
  Install the Stickman Shorts Studio skills for Claude Code.

    .\install.ps1                         # global: ~\.claude\skills
    .\install.ps1 -Project "C:\path\proyek video"   # project: <folder>\.claude\skills
    .\install.ps1 -WithAudioSkills        # also fetch earshot + real-sound (Leonxlnx/earshot) and real-sfx (Clipwing/skills)

  Third-party skills are cloned from their own repositories (their licences apply) and pinned to the
  commits that were used and reviewed for the "Sumur Jernih" production. Read them before use.
#>
param(
  [string]$Project = "",
  [switch]$WithAudioSkills
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($Project) { $target = Join-Path $Project ".claude\skills" } else { $target = Join-Path $HOME ".claude\skills" }
New-Item -ItemType Directory -Force $target | Out-Null

foreach ($s in @("stickman-shorts-studio", "openverse")) {
  $dst = Join-Path $target $s
  if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
  Copy-Item -Recurse (Join-Path $here "skills\$s") $dst
  Write-Host "installed $s -> $dst"
}

if ($WithAudioSkills) {
  $tmp = Join-Path $env:TEMP ("sss-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
  New-Item -ItemType Directory -Force $tmp | Out-Null
  $repos = @(
    @{ url = "https://github.com/Leonxlnx/earshot.git"; dir = "earshot"; commit = "7a7f7c5"; skills = @("earshot", "real-sound") },
    @{ url = "https://github.com/Clipwing/skills.git"; dir = "clipwing"; commit = "edbefcb"; skills = @("real-sfx") }
  )
  foreach ($r in $repos) {
    $d = Join-Path $tmp $r.dir
    git clone --quiet $r.url $d
    git -C $d checkout --quiet $r.commit 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Warning "$($r.dir): commit $($r.commit) not found, using the default branch" }
    foreach ($s in $r.skills) {
      $src = Join-Path $d "skills\$s"
      if (-not (Test-Path $src)) { Write-Warning "$s not found in $($r.url)"; continue }
      $dst = Join-Path $target $s
      if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
      Copy-Item -Recurse $src $dst
      Write-Host "installed $s -> $dst  (from $($r.url))"
    }
  }
  Remove-Item -Recurse -Force $tmp
  Write-Host ""
  Write-Host "earshot CLI/MCP needs a separate install, see skills\stickman-shorts-studio\references\06-tools-mcp-setup.md"
}
Write-Host ""
Write-Host "Done. Restart Claude Code so it picks up the new skills."
