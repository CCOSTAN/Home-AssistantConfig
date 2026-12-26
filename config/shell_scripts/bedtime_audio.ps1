# Two fixed HASS.Agent PowerShell buttons call this file with PowerShell 7.
# Keep it in the current user's HASS.Agent directory, beside Client.
# Only Windows audio for the interactive session is touched. No cloud state.
[CmdletBinding()]
param([Parameter(Mandatory)][ValidateSet('Bedtime','Restore','Status')][string]$Mode)

$ErrorActionPreference = 'Stop'
$statePath = Join-Path $PSScriptRoot 'bedtime-audio.json'
$receipt = Join-Path $PSScriptRoot 'bedtime-audio-last.json'

function Save-AudioRecord($Path, $Record) {
    $tempPath = "$Path.tmp"
    [IO.File]::WriteAllText($tempPath, ($Record | ConvertTo-Json -Compress))
    [IO.File]::Move($tempPath, $Path, $true)
}

function Update-BedtimeAudio($Endpoint, $Level, $Operation) {
    $saved = if ([IO.File]::Exists($statePath)) {
        Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
    }
    if ($Operation -eq 'Status') {
        return [ordered]@{ level = $Level.MasterVolumeLevelScalar; muted = $Level.Mute; pending = ($null -ne $saved) }
    }
    if ($saved -and ($saved.device -ne $Endpoint -or $saved.muted -isnot [bool] -or
            $saved.level -isnot [ValueType] -or $saved.level -lt 0 -or $saved.level -gt 1)) {
        throw 'Invalid snapshot or different audio endpoint. No volume was changed.'
    }
    if ($Operation -eq 'Bedtime') {
        if ($saved) { return 'already-saved' }
        $saved = [ordered]@{ device = $Endpoint; level = $Level.MasterVolumeLevelScalar; muted = $Level.Mute }
        Save-AudioRecord $statePath $saved
        if ($saved.muted) { return 'already-muted' }
        try {
            $Level.Mute = $true
            if (-not $Level.Mute) { throw 'Windows did not mute the endpoint.' }
        } catch {
            if (-not $Level.Mute) { [IO.File]::Delete($statePath) }
            throw
        }
        return 'muted'
    }
    if (-not $saved) { return 'nothing-to-restore' }
    if ($saved.muted) {
        $result = 'originally-muted'
    } elseif (-not $Level.Mute) {
        $result = 'manual-unmute'
    } else {
        # Adjust while muted. Never raise another device or replay a stale restore.
        if ([math]::Abs($Level.MasterVolumeLevelScalar - $saved.level) -gt 0.00001) {
            $Level.MasterVolumeLevelScalar = [float]$saved.level
        }
        if ([math]::Abs($Level.MasterVolumeLevelScalar - $saved.level) -gt 0.0001) {
            throw 'Level readback mismatch. Retaining the snapshot.'
        }
        $Level.Mute = $false
        if ($Level.Mute) { throw 'Windows did not release mute.' }
        $result = 'restored'
    }
    [IO.File]::Delete($statePath)
    return $result
}

$gate = [Threading.Mutex]::new($false, 'Local\HassAgentBedtimeAudio')
$held = $false
$audio = $null
$device = $null
try {
    try { $held = $gate.WaitOne(10000) } catch [Threading.AbandonedMutexException] { $held = $true }
    if (-not $held) { throw 'Another audio operation has not finished.' }
    if ($Mode -eq 'Restore' -and -not [IO.File]::Exists($statePath)) {
        $result = 'nothing-to-restore'
    } else {
        foreach ($assembly in 'NAudio.Core.dll','NAudio.Wasapi.dll') {
            [void][Reflection.Assembly]::LoadFrom((Join-Path $PSScriptRoot "Client\$assembly"))
        }
        $audio = [NAudio.CoreAudioApi.MMDeviceEnumerator]::new()
        if ($Mode -eq 'Restore') {
            $prior = Get-Content -Raw -LiteralPath $statePath | ConvertFrom-Json
            $device = $audio.GetDevice($prior.device)
            if ($device.State -ne 'Active') { throw 'Original audio endpoint is offline.' }
        } else {
            $device = $audio.GetDefaultAudioEndpoint('Render', 'Multimedia')
        }
        $result = Update-BedtimeAudio $device.ID $device.AudioEndpointVolume $Mode
    }
    if ($Mode -ne 'Status') {
        Save-AudioRecord $receipt @{ time = [datetime]::UtcNow; mode = $Mode; result = $result }
    }
    $result
} catch {
    if ($held -and $Mode -ne 'Status') {
        Save-AudioRecord $receipt @{ time = [datetime]::UtcNow; mode = $Mode; result = 'failed' }
    }
    throw
} finally {
    if ($null -ne $device) { $device.Dispose() }
    if ($null -ne $audio) { $audio.Dispose() }
    if ($held) { $gate.ReleaseMutex() }
    $gate.Dispose()
}
