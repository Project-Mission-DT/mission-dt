<#
.SYNOPSIS
    Flies the campaign of experiment X1 in WSL2, one session after the
    other, without attendance (doc/x1.md).

.DESCRIPTION
    Each session starts on a fresh WSL2 virtual machine and begins as soon
    as the one before it ends. Windows is kept awake while this script runs
    (no setting is changed; the request ends with the script).

    After a power failure or a restart of Windows, run the same command
    again: the campaign goes on from the last finished flight. Only the
    flights that were in the air are flown again. The seed is needed only
    the first time and is ignored afterwards.

    Close every WSL window, Docker Desktop, browsers and IDEs first: the
    shutdown before each session stops every WSL distribution.

    The Windows log is written to %TEMP%\mission-dt-x1-<name>.log.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_x1.ps1 -Rehearsal -CopyTo D:\Temp

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_x1.ps1 -Seed "<32 hexadecimal digits>" -CopyTo D:\Temp

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_x1.ps1 -CopyTo D:\Temp
#>
param(
    [string]$Seed = "",
    [string]$Name = "",
    [switch]$Rehearsal,
    [string]$Distro = "Ubuntu",
    [string]$RepoInHome = "projetos/mission-dt",
    [ValidateRange(0, 3600)]
    [int]$SettleSeconds = 60,
    [string]$CopyTo = ""
)

$ErrorActionPreference = "Stop"

if (-not $Name) {
    if ($Rehearsal) { $Name = "rehearsal" } else { $Name = "main" }
}
if ($Rehearsal -and -not $Seed) {
    $Seed = "0" * 32
}
$Seed = $Seed -replace '\s', ''
$logFile = Join-Path $env:TEMP "mission-dt-x1-$Name.log"

function Write-Log {
    param([string]$Message)
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Write-Host $line
    Add-Content -Path $logFile -Value $line
}

$linuxCopy = ""
if ($CopyTo) {
    if ($CopyTo -notmatch '^([A-Za-z]):\\?(.*)$') {
        Write-Host "error: -CopyTo must be a Windows path such as D:\Temp"
        exit 2
    }
    $linuxCopy = ("/mnt/" + $Matches[1].ToLower() + "/" + ($Matches[2] -replace '\\', '/')).TrimEnd('/')
    New-Item -ItemType Directory -Force -Path $CopyTo | Out-Null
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
    Write-Log "log: ${logFile}"
    $system = (Get-PSDrive -Name $env:SystemDrive.TrimEnd(':')).Free / 1GB
    Write-Log ("free on {0} {1:N0} GB" -f $env:SystemDrive, $system)
    if ($system -lt 10) {
        throw "less than 10 GB free on $($env:SystemDrive), where WSL usually keeps its disk"
    }

    while ($true) {
        & wsl.exe --shutdown
        Start-Sleep -Seconds 5

        $wslArgs = @(
            "-d", $Distro, "--cd", "~", "--exec", "bash",
            "$RepoInHome/scripts/run_x1.sh", $Name,
            "--settle", "$SettleSeconds"
        )
        if ($Rehearsal) { $wslArgs += "--rehearsal" }
        if ($Seed) { $wslArgs += @("--seed", $Seed) }
        if ($linuxCopy) { $wslArgs += @("--copy-to", $linuxCopy) }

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
} finally {
    [void][MissionDt.Power]::SetThreadExecutionState($release)
    Write-Log "end of the script, status ${code}"
}
if ($code -eq 10) { exit 0 }
exit $code
