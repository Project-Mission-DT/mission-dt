<#
.SYNOPSIS
    Flies the campaign of experiment X1b in WSL2, one session after the
    other, without attendance (doc/x1b.md).

.DESCRIPTION
    Each session starts on a fresh WSL2 virtual machine and begins as soon
    as the one before it ends. Windows is kept awake while this script runs
    (no setting is changed; the request ends with the script).

    Everything is written below -Folder, on the disk that you choose. The
    flights in the air are kept in memory.

    After a power failure or a restart of Windows, run the same command
    again: the campaign goes on from the last finished flight. With
    -AutoStart it does so by itself when you sign in to Windows: a small
    file is put in your Startup folder, and it is removed when every flight
    was flown. -RemoveAutoStart removes it at any time. No other setting is
    changed, and no administrator rights are needed.

    Close every WSL window, Docker Desktop, browsers and IDEs first: the
    shutdown before each session stops every WSL distribution.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_x1b.ps1 -Rehearsal

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_x1b.ps1 -Seed "<32 hexadecimal digits>" -AutoStart

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_x1b.ps1 -RemoveAutoStart
#>
param(
    [string]$Seed = "",
    [string]$Name = "",
    [switch]$Rehearsal,
    [string]$Distro = "Ubuntu",
    [string]$RepoInHome = "projetos/mission-dt",
    [ValidateRange(0, 3600)]
    [int]$SettleSeconds = 60,
    [string]$Folder = "D:\Temp",
    [switch]$AutoStart,
    [switch]$RemoveAutoStart
)

$ErrorActionPreference = "Stop"

$startup = Join-Path ([Environment]::GetFolderPath("Startup")) "mission-dt-x1b.cmd"
if ($RemoveAutoStart) {
    if (Test-Path $startup) {
        Remove-Item $startup
        Write-Host "removed: $startup"
    } else {
        Write-Host "there was nothing to remove"
    }
    exit 0
}

if (-not $Name) {
    if ($Rehearsal) { $Name = "rehearsal" } else { $Name = "main" }
}
if ($Name -notmatch '^[A-Za-z0-9][A-Za-z0-9-]*$') {
    Write-Host "error: -Name takes letters, digits and hyphens"
    exit 2
}
if ($Rehearsal -and -not $Seed) {
    $Seed = "0" * 32
}
$Seed = $Seed -replace '\s', ''
if ($Folder -notmatch '^([A-Za-z]):\\?(.*)$') {
    Write-Host "error: -Folder must be a Windows path such as D:\Temp"
    exit 2
}
$drive = $Matches[1]
$linuxFolder = ("/mnt/" + $drive.ToLower() + "/" + ($Matches[2] -replace '\\', '/')).TrimEnd('/')
$linuxFolder = "$linuxFolder/mission-dt-x1b-$Name"
$campaign = Join-Path $Folder "mission-dt-x1b-$Name"
New-Item -ItemType Directory -Force -Path $campaign | Out-Null
$logFile = Join-Path $campaign "windows.log"

function Write-Log {
    param([string]$Message)
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Write-Host $line
    Add-Content -Path $logFile -Value $line
}

# Only one at a time: each session begins by restarting WSL, which would
# stop the flights of the other one.
$mutex = New-Object System.Threading.Mutex($false, "Local\mission-dt-x1b")
try {
    $mine = $mutex.WaitOne(0)
} catch [System.Threading.AbandonedMutexException] {
    $mine = $true
}
if (-not $mine) {
    Write-Host "error: the campaign is already running in another window"
    exit 4
}

# Keep Windows awake while the script runs (ES_CONTINUOUS and
# ES_SYSTEM_REQUIRED); the request ends when the script ends.
if (-not ("MissionDt.Power" -as [type])) {
    Add-Type -Namespace MissionDt -Name Power -MemberDefinition @"
[System.Runtime.InteropServices.DllImport("kernel32.dll")]
public static extern uint SetThreadExecutionState(uint esFlags);
"@
}
$awake = [uint32]2147483649      # 0x80000001
$release = [uint32]2147483648    # 0x80000000

$code = 1
$errorsInARow = 0
try {
    [void][MissionDt.Power]::SetThreadExecutionState($awake)
    Write-Log "campaign ${Name}: starts or goes on (distribution ${Distro}, ~/${RepoInHome})"
    Write-Log "everything goes to ${campaign}"
    foreach ($letter in @($drive, $env:SystemDrive.TrimEnd(':')) | Select-Object -Unique) {
        $free = (Get-PSDrive -Name $letter).Free / 1GB
        Write-Log ("free on {0}: {1:N0} GB" -f $letter, $free)
    }
    if ((Get-PSDrive -Name $env:SystemDrive.TrimEnd(':')).Free -lt 2GB) {
        throw "less than 2 GB free on $($env:SystemDrive): Windows and WSL may stop"
    }
    if ($AutoStart) {
        $lines = @(
            "@echo off",
            "rem Goes on with the flights of Mission-DT after a restart of Windows.",
            "rem scripts\run_x1b.ps1 -RemoveAutoStart removes this file.",
            "timeout /t 60",
            "powershell -NoExit -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Name $Name -Distro $Distro -RepoInHome `"$RepoInHome`" -Folder `"$Folder`""
        )
        Set-Content -Path $startup -Value $lines -Encoding Default
        Write-Log "it goes on by itself after a restart: ${startup}"
    }

    while ($true) {
        & wsl.exe --shutdown
        Start-Sleep -Seconds 5

        $wslArgs = @(
            "-d", $Distro, "--cd", "~", "--exec", "bash",
            "$RepoInHome/scripts/run_x1b.sh", $linuxFolder,
            "--settle", "$SettleSeconds"
        )
        if ($Rehearsal) { $wslArgs += "--rehearsal" }
        if ($Seed) { $wslArgs += @("--seed", $Seed) }

        & wsl.exe @wslArgs
        $code = $LASTEXITCODE
        if ($code -eq 0) {
            $errorsInARow = 0
            Write-Log "session done, the next one starts now"
            continue
        }
        if ($code -eq 10) {
            Write-Log "every flight of the campaign was flown"
            break
        }
        if ($code -eq 3) {
            Write-Log "stopped: a calibration flight went past a declared limit (see above)"
            break
        }
        if ($code -eq 2 -or $code -eq 4) {
            Write-Log "stopped: something must be put right first (see above); then run the same command again"
            break
        }
        $errorsInARow++
        if ($errorsInARow -ge 3) {
            Write-Log "stopped: three errors in a row, the last one with status ${code}"
            break
        }
        Write-Log "the session ended with status ${code}; it goes on in one minute"
        Start-Sleep -Seconds 60
    }
    if (($code -eq 10 -or $code -eq 3) -and -not $Rehearsal -and (Test-Path $startup)) {
        Remove-Item $startup
        Write-Log "the automatic start was removed"
    }
} finally {
    [void][MissionDt.Power]::SetThreadExecutionState($release)
    Write-Log "end of the script, status ${code}"
    $mutex.ReleaseMutex()
}
if ($code -eq 10) { exit 0 }
exit $code
