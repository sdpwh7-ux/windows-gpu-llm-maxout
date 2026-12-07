<#
.SYNOPSIS
    Verify which GPU (iGPU vs NVIDIA dGPU) each running process is actually using.
    Reports live NVIDIA VRAM free/used plus per-process Dedicated VRAM and 3D engine split.
#>
param(
    [string]$Filter = ""
)

Write-Host "=== 1. NVIDIA GPU Summary (nvidia-smi) ===" -ForegroundColor Cyan
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    nvidia-smi --query-gpu=name,memory.used,memory.free,utilization.gpu,power.draw,temperature.gpu --format=csv
} else {
    Write-Warning "nvidia-smi not found in PATH."
}

Write-Host "`n=== 2. Detected Display Adapters (WMI) ===" -ForegroundColor Cyan
Get-CimInstance Win32_VideoController | Select-Object Name, AdapterCompatibility, DriverVersion | Format-Table -AutoSize

Write-Host "=== 3. Per-Process Dedicated GPU Memory (> 5 MiB) ===" -ForegroundColor Cyan
$procMap = @{}
Get-Process | ForEach-Object { $procMap[$_.Id] = $_.Name }

$memSamples = (Get-Counter '\GPU Process Memory(*)\Dedicated Usage' -ErrorAction SilentlyContinue).CounterSamples |
    Where-Object { $_.CookedValue -ge 5MB } |
    Sort-Object CookedValue -Descending

$rows = foreach ($s in $memSamples) {
    $m = [regex]::Match($s.InstanceName, 'pid_(\d+)_luid_0x[0-9a-f]+_(0x[0-9a-f]+)')
    if ($m.Success) {
        $procId = [int]$m.Groups[1].Value
        $pName = if ($procMap.ContainsKey($procId)) { $procMap[$procId] } else { "PID_$procId" }
        if ($Filter -and ($pName -notmatch $Filter)) { continue }
        [PSCustomObject]@{
            Process      = $pName
            PID          = $procId
            AdapterLUID  = $m.Groups[2].Value
            DedicatedMiB = [math]::Round($s.CookedValue / 1MB, 1)
        }
    }
}
$rows | Select-Object -First 30 | Format-Table -AutoSize

Write-Host "=== 4. Per-Process Active GPU Engine Utilization (> 1%) ===" -ForegroundColor Cyan
$engSamples = (Get-Counter '\GPU Engine(*)\Utilization Percentage' -ErrorAction SilentlyContinue).CounterSamples |
    Where-Object { $_.CookedValue -ge 1.0 } |
    Sort-Object CookedValue -Descending

$erows = foreach ($s in $engSamples) {
    $m = [regex]::Match($s.InstanceName, 'pid_(\d+)_luid_0x[0-9a-f]+_(0x[0-9a-f]+).*engtype_(\w+)')
    if ($m.Success) {
        $procId = [int]$m.Groups[1].Value
        $pName = if ($procMap.ContainsKey($procId)) { $procMap[$procId] } else { "PID_$procId" }
        if ($Filter -and ($pName -notmatch $Filter)) { continue }
        [PSCustomObject]@{
            Process     = $pName
            PID         = $procId
            AdapterLUID = $m.Groups[2].Value
            Engine      = $m.Groups[3].Value
            UtilPct     = [math]::Round($s.CookedValue, 1)
        }
    }
}
$erows | Select-Object -First 20 | Format-Table -AutoSize
Write-Host "Note: Different AdapterLUID values correspond to your iGPU vs NVIDIA dGPU (compare against strata/python PID to identify your NVIDIA LUID)."
