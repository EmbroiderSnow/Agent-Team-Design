param(
  [ValidateSet("user", "project", "plugin")]
  [string]$Scope = "user",
  [string]$Target = ".",
  [switch]$ApplyAgentsMd
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Timestamp = Get-Date -Format "yyyyMMddHHmmss"

function Backup-And-CopyDir([string]$Source, [string]$Destination) {
  if (Test-Path $Destination) {
    $Backup = "$Destination.bak-agent-team-$Timestamp"
    Move-Item $Destination $Backup
    Write-Host "Backup: $Backup"
  }
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Destination) | Out-Null
  Copy-Item -Recurse -Force $Source $Destination
  Write-Host "Installed: $Destination"
}

function Install-Skills([string]$Base) {
  New-Item -ItemType Directory -Force -Path $Base | Out-Null
  Get-ChildItem "$Root\skills" -Directory | ForEach-Object {
    Backup-And-CopyDir $_.FullName (Join-Path $Base $_.Name)
  }
}

function Install-Agents([string]$Base) {
  New-Item -ItemType Directory -Force -Path $Base | Out-Null
  Get-ChildItem "$Root\templates\project\.codex\agents\*.toml" | ForEach-Object {
    $Dest = Join-Path $Base $_.Name
    if (Test-Path $Dest) { Copy-Item $Dest "$Dest.bak-agent-team-$Timestamp" }
    Copy-Item -Force $_.FullName $Dest
    Write-Host "Installed: $Dest"
  }
}

switch ($Scope) {
  "user" {
    Install-Skills "$HOME\.agents\skills"
    Install-Agents "$HOME\.codex\agents"
    Backup-And-CopyDir "$Root\tools" "$HOME\.codex\agent-team-workflow"
    New-Item -ItemType Directory -Force -Path "$HOME\.codex\agent-team-workflow\examples" | Out-Null
    Copy-Item -Recurse -Force "$Root\examples\*" "$HOME\.codex\agent-team-workflow\examples\"
    py -3 "$Root\tools\merge_codex_config.py" "$HOME\.codex\config.toml"
    Write-Host "User installation complete. Start a new Codex session."
  }
  "project" {
    $Resolved = (Resolve-Path $Target).Path
    Install-Skills "$Resolved\.agents\skills"
    Install-Agents "$Resolved\.codex\agents"
    Backup-And-CopyDir "$Root\tools" "$Resolved\.codex\agent-team-workflow"
    New-Item -ItemType Directory -Force -Path "$Resolved\agent-team" | Out-Null
    Copy-Item -Recurse -Force "$Root\templates\project\agent-team\*" "$Resolved\agent-team\"
    Copy-Item -Force "$Root\templates\project\AGENTS.agent-team-snippet.md" "$Resolved\AGENTS.agent-team-snippet.md"
    py -3 "$Root\tools\merge_codex_config.py" "$Resolved\.codex\config.toml"
    if ($ApplyAgentsMd) {
      py -3 "$Root\tools\apply_agents_block.py" "$Resolved\AGENTS.md" "$Root\templates\project\AGENTS.agent-team-snippet.md"
    }
    Write-Host "Project installation complete: $Resolved"
  }
  "plugin" {
    $Dest = "$HOME\.codex\plugins\codex-agent-team-workflow"
    Backup-And-CopyDir $Root $Dest
    py -3 "$Root\tools\merge_marketplace.py" "$HOME\.agents\plugins\marketplace.json"
    Write-Host "Plugin registered. Use /plugins to install it, then start a new session."
    Write-Host "For custom agents, also run: .\install.ps1 -Scope user"
  }
}
