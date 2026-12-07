<#
.SYNOPSIS
    Universal Windows iGPU VRAM Offloader for Local LLM / AI Workstations.
    Pins desktop browsers, Electron/IDE apps, chat/office suites, remote-desktop tools,
    and Android emulators (MuMu, LDPlayer, BlueStacks, Nox) to the Power-Saving iGPU
    (AMD Radeon iGPU or Intel UHD/Iris/Arc iGPU) via HKCU UserGpuPreferences (GpuPreference=1;).

.DESCRIPTION
    Keeps your NVIDIA discrete GPU (12GB / 16GB / 24GB / 32GB) clean for Local LLMs and CUDA compute,
    even when your monitor remains plugged into the NVIDIA GPU (Route B).
    Fully reversible with -Undo.

.EXAMPLE
    .\offload_desktop_to_igpu.ps1
    .\offload_desktop_to_igpu.ps1 -ExtraPaths "D:\MyApp\app.exe"
    .\offload_desktop_to_igpu.ps1 -Undo
#>
param(
    [switch]$Undo,
    [string[]]$ExtraPaths = @()
)

$ErrorActionPreference = "SilentlyContinue"
$regPath = 'HKCU:\Software\Microsoft\DirectX\UserGpuPreferences'
if (-not (Test-Path $regPath)) { New-Item -Path $regPath -Force | Out-Null }

# 1. Auto-detect running desktop / browser / Electron / chat / remote / emulator processes
$targetNames = @(
    # Browsers & WebView
    'chrome', 'msedge', 'msedgewebview2', 'firefox', 'brave', 'opera', 'arc',
    # Chat, Office & Productivity
    'Weixin', 'WeChat', 'WeChatAppEx', 'QQ', 'DingTalk', 'Feishu', 'Lark',
    'Discord', 'Slack', 'Telegram', 'Notion', 'Obsidian',
    'wps', 'et', 'wpp', 'promecefpluginhost', 'WINWORD', 'EXCEL', 'POWERPNT',
    # Terminals, Editors & AI Clients
    'Code', 'Cursor', 'Windsurf', 'Antigravity', 'T3 Code (Beta)', 'Alma',
    'WindowsTerminal', 'FlClash', 'Clash Verge',
    # Remote Desktop
    'GameViewer', 'GameViewerServer', 'ToDesk', 'SunloginClient', 'AnyDesk', 'rustdesk', 'parsec',
    # Android Emulators (UI + Hypervisor renderers)
    'MuMuNxMain', 'MuMuNxLauncher', 'MuMuManager', 'MuMuNxDevice',
    'NemuShell', 'MuMuVMMHeadless', 'MuMuNxHeadless', 'CefViewWing', 'vkms', 'nevkms',
    'dnplayer', 'LdVBoxHeadless', 'HD-Player', 'Nox'
)

$foundPaths = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)

Get-Process | Where-Object { $targetNames -contains $_.Name -and $_.Path } | ForEach-Object {
    [void]$foundPaths.Add($_.Path)
}

# 2. Also scan common Android Emulator hypervisor folders (e.g., MuMu stores its VMM renderer under C:\Program Files)
$emulatorRoots = @(
    'C:\Program Files\MuMuVMMVbox',
    'C:\Program Files\MuMuNxVbox',
    'C:\Program Files\BlueStacks_nxt',
    'C:\Program Files\ldplayer9box'
)
foreach ($root in $emulatorRoots) {
    if (Test-Path $root) {
        Get-ChildItem $root -Recurse -Filter '*.exe' | Where-Object {
            $_.Name -match 'Headless|SVC|Player|Device|Render|vkms|Nemu'
        } | ForEach-Object {
            [void]$foundPaths.Add($_.FullName)
        }
    }
}

# 3. Include user-supplied extra paths
foreach ($p in $ExtraPaths) {
    if ($p -and (Test-Path $p)) { [void]$foundPaths.Add((Resolve-Path $p).Path) }
}

$sorted = $foundPaths | Sort-Object
foreach ($exe in $sorted) {
    if ($Undo) {
        Remove-ItemProperty -Path $regPath -Name $exe -ErrorAction SilentlyContinue
        Write-Host "[Removed ] $exe"
    } else {
        New-ItemProperty -Path $regPath -Name $exe -Value 'GpuPreference=1;' -PropertyType String -Force | Out-Null
        Write-Host "[iGPU = 1] $exe"
    }
}

Write-Host "`nDone: processed $($sorted.Count) executables."
if (-not $Undo) {
    Write-Host "Tip: Fully restart running apps (or reboot once) for all processes to migrate to your iGPU."
    Write-Host "Tip: For Android emulators (e.g. MuMu), pick DirectX rendering mode for best Windows iGPU compliance."
}
