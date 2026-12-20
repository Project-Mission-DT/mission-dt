<#
.SYNOPSIS
    Runs measurement sessions of Mission-DT in WSL2, one after another,
    without attendance (ADR 0004, baseline sessions).

.DESCRIPTION
    Before each session WSL is shut down, so that every session starts on
    a fresh WSL2 virtual machine; the session itself is
    scripts/run_session.sh inside the Linux distribution. Windows is kept
    awake while this script runs (no setting is changed; the request ends
    with the script). At the end scripts/finish_batch.sh writes the session
    summaries and an archive, optionally copied to a Windows folder.

    Close every WSL window, Docker Desktop, browsers and IDEs first: the
    shutdown before each session stops every WSL distribution.

    Sessions go to results/sessions/<batch>/sNN in the WSL copy of the
    repository (results/scratch/sessions/<batch>/sNN with -Quick). The
    Windows log is written to %TEMP%\mission-dt-sessions-<batch>.log.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_sessions.ps1 -Sessions 2 -Quick -SettleSeconds 5 -CopyTo D:\Temp

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\run_sessions.ps1 -Sessions 10 -CopyTo D:\Temp
#>
param(
    [ValidateRange(1, 100)]
    [int]$Sessions = 10,
    [string]$Distro = "Ubuntu",
    [string]$RepoInHome = "projetos/mission-dt",
    [string[]]$Specs = @(
        "experiments/specs/x0-e1.toml",
        "experiments/specs/x0-e2.toml",
        "experiments/specs/x0-e3.toml",
        "experiments/specs/x0-e4.toml"
    ),
    [switch]$Quick,
    [string]$Batch = "",
    [ValidateRange(0, 3600)]
    [int]$SettleSeconds = 60,
    [string]$CopyTo = ""
)

$ErrorActionPreference = "Stop"

if (-not $Batch) {
    $Batch = Get-Date -Format "yyyyMMdd-HHmm"
}
if ($Quick) {
    $root = "results/scratch/sessions/$Batch"
} else {
    $root = "results/sessions/$Batch"
}
$logFile = Join-Path $env:TEMP "mission-dt-sessions-$Batch.log"

function Write-Log {
    param([string]$Message)
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Write-Host $line
    Add-Content -Path $logFile -Value $line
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

$failed = 0
try {
    [void][MissionDt.Power]::SetThreadExecutionState($awake)
    Write-Log "batch ${Batch}: ${Sessions} sessions into ${root} (distribution ${Distro}, ~/${RepoInHome})"
    Write-Log "log: ${logFile}"

    $scheme = (powercfg /getactivescheme) -join " "
    if ($scheme -notmatch "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c") {
        Write-Log "warning: the active power plan is not High performance: ${scheme}"
    }

    & wsl.exe -d $Distro --cd "~" --exec test -f "$RepoInHome/scripts/run_session.sh"
    if ($LASTEXITCODE -ne 0) {
        throw "scripts/run_session.sh not found in ~/${RepoInHome} of ${Distro}"
    }

    for ($k = 1; $k -le $Sessions; $k++) {
        $name = "s{0:D2}" -f $k
        Write-Log "session ${name} of ${Sessions}: shutting WSL down"
        & wsl.exe --shutdown
        Start-Sleep -Seconds 5

        $wslArgs = @(
            "-d", $Distro, "--cd", "~", "--exec", "bash",
            "$RepoInHome/scripts/run_session.sh",
            "--settle", "$SettleSeconds"
        )
        if ($Quick) {
            $wslArgs += "--quick"
        }
        $wslArgs += "$root/$name"
        $wslArgs += $Specs

        Write-Log "session ${name}: started"
        & wsl.exe @wslArgs
        $code = $LASTEXITCODE
        Write-Log "session ${name}: exit status ${code}"
        if ($code -ne 0) {
            $failed++
        }
    }

    $finishArgs = @(
        "-d", $Distro, "--cd", "~", "--exec", "bash",
        "$RepoInHome/scripts/finish_batch.sh", $root
    )
    if ($CopyTo) {
        if ($CopyTo -match '^([A-Za-z]):\\?(.*)$') {
            $linuxPath = "/mnt/" + $Matches[1].ToLower() + "/" + ($Matches[2] -replace '\\', '/')
            $finishArgs += $linuxPath.TrimEnd('/')
        } else {
            Write-Log "warning: -CopyTo must be a Windows path such as D:\Temp; the archive stays in WSL"
        }
    }
    Write-Log "closing the batch"
    & wsl.exe @finishArgs
} finally {
    [void][MissionDt.Power]::SetThreadExecutionState($release)
    Write-Log "done: $($Sessions - $failed) of ${Sessions} sessions ended with exit status 0"
}
exit $failed
