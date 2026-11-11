<#
.SYNOPSIS
  CreatorCut environment + fixture probe (read-only).

.DESCRIPTION
  Reports what CreatorCut needs to know about this Windows PC: OS, CPU, RAM,
  NVIDIA GPU/driver/VRAM, disks, FFmpeg build and capabilities (licence flags,
  NVENC/NVDEC, filters), Node/Python presence, and optionally a metadata
  summary of iPhone fixture clips.

  It changes nothing on the system. The only files it writes are the report
  (in -OutDir) and one temporary test video in %TEMP% that it deletes.
  Personal paths are shown as "~", and GPS/location tags are removed from the
  saved clip metadata.

  Compatible with Windows PowerShell 5.1 and PowerShell 7.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\probe.ps1
  powershell -NoProfile -ExecutionPolicy Bypass -File .\probe.ps1 -FixturesDir C:\CreatorCut\fixtures\raw
#>
[CmdletBinding()]
param(
    [string]$FixturesDir = '',
    [string]$OutDir = (Join-Path $env:USERPROFILE 'CreatorCut\probe'),
    [switch]$SkipGpuTests
)

$ProbeVersion = '0.1.0'
$report = New-Object System.Collections.ArrayList
$data = [ordered]@{ probe_version = $ProbeVersion; generated = (Get-Date).ToString('s') }

function Add-Line([string]$s = '') { [void]$script:report.Add($s) }
function Add-Section([string]$title) { Add-Line ''; Add-Line ('== ' + $title + ' ==') }

function Hide-Personal([string]$s) {
    if ([string]::IsNullOrEmpty($s)) { return $s }
    if ($env:USERPROFILE) { $s = $s.Replace($env:USERPROFILE, '~') }
    return $s
}

function Join-Args([string[]]$a) {
    $quoted = foreach ($x in $a) {
        if ($x -eq '') { '""' }
        elseif ($x -match '[\s"]') { '"' + ($x -replace '"', '\"') + '"' }
        else { $x }
    }
    return ($quoted -join ' ')
}

# Runs a program with an argument array; captures stdout/stderr without a shell.
function Invoke-Native([string]$Exe, [string[]]$ArgList, [int]$TimeoutSec = 300) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $Exe
    $psi.Arguments = Join-Args $ArgList
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    try { $p = [System.Diagnostics.Process]::Start($psi) }
    catch { return [pscustomobject]@{ Code = -2; Out = ''; Err = $_.Exception.Message; Seconds = 0 } }
    $o = $p.StandardOutput.ReadToEndAsync()
    $e = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit($TimeoutSec * 1000)) {
        try { $p.Kill() } catch {}
        return [pscustomobject]@{ Code = -1; Out = ''; Err = 'timed out'; Seconds = $TimeoutSec }
    }
    $p.WaitForExit()
    return [pscustomobject]@{
        Code = $p.ExitCode; Out = $o.Result; Err = $e.Result
        Seconds = [math]::Round($sw.Elapsed.TotalSeconds, 2)
    }
}

function Find-Exe([string]$name) {
    $c = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { return $c.Source }
    return $null
}

function ConvertFrom-Fraction([string]$s) {
    if ([string]::IsNullOrEmpty($s)) { return $null }
    $p = $s.Split('/')
    if ($p.Count -eq 2) {
        if ([double]$p[1] -eq 0) { return $null }
        return [double]$p[0] / [double]$p[1]
    }
    return [double]$s
}

function First-Line([string]$s) {
    if ([string]::IsNullOrEmpty($s)) { return '' }
    return ($s -split "`r?`n")[0].Trim()
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

Add-Line ('CreatorCut probe ' + $ProbeVersion + '  ' + $data.generated)

# ---------------------------------------------------------------- System
Add-Section 'System'
try {
    $os = Get-CimInstance Win32_OperatingSystem
    $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
    $ramGb = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
    $data.os = ($os.Caption + ' ' + $os.Version + ' build ' + $os.BuildNumber)
    $data.cpu = [ordered]@{ name = $cpu.Name.Trim(); cores = $cpu.NumberOfCores; threads = $cpu.NumberOfLogicalProcessors }
    $data.ram_gb = $ramGb
    Add-Line ('OS:   ' + $data.os)
    Add-Line ('CPU:  ' + $data.cpu.name + ' (' + $cpu.NumberOfCores + 'C/' + $cpu.NumberOfLogicalProcessors + 'T)')
    Add-Line ('RAM:  ' + $ramGb + ' GB')
} catch { Add-Line ('system query failed: ' + $_.Exception.Message) }

# ---------------------------------------------------------------- GPU
Add-Section 'GPU'
try {
    foreach ($vc in Get-CimInstance Win32_VideoController) {
        Add-Line ('Adapter: ' + $vc.Name + '  driver ' + $vc.DriverVersion)
    }
} catch { Add-Line ('adapter query failed: ' + $_.Exception.Message) }
$smi = Find-Exe 'nvidia-smi'
if ($smi) {
    $q = Invoke-Native $smi @('--query-gpu=name,driver_version,memory.total,pcie.link.gen.max,pcie.link.width.max', '--format=csv,noheader')
    $plain = Invoke-Native $smi @()
    $cuda = ''
    if ($plain.Out -match 'CUDA Version:\s*([\d.]+)') { $cuda = $Matches[1] }
    $data.nvidia = [ordered]@{ query = (First-Line $q.Out); cuda_driver_api = $cuda }
    Add-Line ('nvidia-smi: ' + (First-Line $q.Out))
    Add-Line ('CUDA (driver supports up to): ' + $cuda)
} else {
    $data.nvidia = $null
    Add-Line 'nvidia-smi: NOT FOUND (NVIDIA driver missing or not on PATH)'
}

# ---------------------------------------------------------------- Disks
Add-Section 'Disks'
try {
    foreach ($d in Get-PhysicalDisk) {
        Add-Line ('Physical: ' + $d.FriendlyName + '  ' + $d.MediaType + '  ' + $d.BusType + '  ' + [math]::Round($d.Size / 1GB) + ' GB')
    }
} catch { Add-Line ('physical disk query failed: ' + $_.Exception.Message) }
try {
    foreach ($v in Get-Volume | Where-Object { $_.DriveLetter -and $_.DriveType -eq 'Fixed' }) {
        Add-Line ('Volume ' + $v.DriveLetter + ':  free ' + [math]::Round($v.SizeRemaining / 1GB) + ' GB of ' + [math]::Round($v.Size / 1GB) + ' GB  (' + $v.FileSystem + ')')
    }
} catch { Add-Line ('volume query failed: ' + $_.Exception.Message) }

# ---------------------------------------------------------------- Tools
Add-Section 'Tools'
$tools = [ordered]@{}
$ffmpeg = Find-Exe 'ffmpeg'
$ffprobe = Find-Exe 'ffprobe'
foreach ($t in @(
        @{ n = 'ffmpeg'; a = @('-hide_banner', '-version') },
        @{ n = 'ffprobe'; a = @('-hide_banner', '-version') },
        @{ n = 'node'; a = @('--version') },
        @{ n = 'python'; a = @('--version') },
        @{ n = 'py'; a = @('--version') },
        @{ n = 'git'; a = @('--version') },
        @{ n = 'nvcc'; a = @('--version') })) {
    $exe = Find-Exe $t.n
    if ($exe) {
        $r = Invoke-Native $exe $t.a 30
        $line = First-Line ($r.Out + $r.Err)
        if ($t.n -eq 'nvcc') { $line = (($r.Out -split "`r?`n") | Where-Object { $_ -match 'release' } | Select-Object -First 1) }
        # The Microsoft Store "python" stub opens the Store instead of running Python.
        if ($exe -match 'WindowsApps' -and $t.n -match '^python') { $line = $line + '  [Microsoft Store alias - may be a stub]' }
        $tools[$t.n] = [ordered]@{ path = (Hide-Personal $exe); version = $line }
        Add-Line (('{0,-8}' -f $t.n) + $line + '   (' + (Hide-Personal $exe) + ')')
    } else {
        $tools[$t.n] = $null
        Add-Line (('{0,-8}' -f $t.n) + 'NOT FOUND')
    }
}
$data.tools = $tools

# ---------------------------------------------------------------- FFmpeg capabilities
if ($ffmpeg) {
    Add-Section 'FFmpeg capabilities'
    $ver = Invoke-Native $ffmpeg @('-hide_banner', '-version')
    $cfgLine = (($ver.Out -split "`r?`n") | Where-Object { $_ -match '^configuration:' } | Select-Object -First 1)
    $licence = 'LGPL'
    if ($cfgLine -match '--enable-gpl') { $licence = 'GPL' }
    if ($cfgLine -match '--enable-nonfree') { $licence = $licence + ' + NONFREE (not redistributable)' }
    if ($cfgLine -match '--enable-version3') { $licence = $licence + ' v3' }
    Add-Line ('Build licence (from configure flags): ' + $licence)

    $enc = (Invoke-Native $ffmpeg @('-hide_banner', '-encoders')).Out
    $hw = (Invoke-Native $ffmpeg @('-hide_banner', '-hwaccels')).Out
    $flt = (Invoke-Native $ffmpeg @('-hide_banner', '-filters')).Out
    $caps = [ordered]@{ licence = $licence }
    foreach ($name in @('h264_nvenc', 'hevc_nvenc', 'av1_nvenc', 'libx264', 'libx265', 'aac', 'libopus')) {
        $caps['enc_' + $name] = [bool]($enc -match ('\s' + $name + '\s'))
    }
    foreach ($name in @('cuda', 'd3d11va', 'dxva2', 'vulkan')) {
        $caps['hwaccel_' + $name] = [bool]($hw -match ('(?m)^\s*' + $name + '\s*$'))
    }
    foreach ($name in @('libplacebo', 'zscale', 'tonemap', 'scale_cuda', 'subtitles', 'ass', 'drawtext',
            'loudnorm', 'arnndn', 'afftdn', 'silencedetect', 'vidstabdetect')) {
        $caps['filter_' + $name] = [bool]($flt -match ('\s' + $name + '\s'))
    }
    $data.ffmpeg = $caps
    $yes = @(); $no = @()
    foreach ($k in $caps.Keys) { if ($k -ne 'licence') { if ($caps[$k]) { $yes += $k } else { $no += $k } } }
    Add-Line ('Present: ' + ($yes -join ', '))
    Add-Line ('Missing: ' + ($no -join ', '))

    # ------------------------------------------------------------ GPU functional tests
    if (-not $SkipGpuTests) {
        Add-Section 'GPU functional tests (synthetic video, nothing kept)'
        $tmp = Join-Path $env:TEMP ('cc_probe_' + [guid]::NewGuid().ToString('N') + '.mp4')
        $tests = [ordered]@{}

        $r = Invoke-Native $ffmpeg @('-hide_banner', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=3840x2160:rate=30',
            '-t', '5', '-c:v', 'h264_nvenc', '-f', 'null', '-')
        $tests.h264_nvenc_4k = [ordered]@{ ok = ($r.Code -eq 0); seconds = $r.Seconds; error = (First-Line $r.Err) }
        Add-Line ('h264_nvenc 4K30 x150 frames: ' + $(if ($r.Code -eq 0) { 'PASS' } else { 'FAIL ' + (First-Line $r.Err) }) + '  ' + $r.Seconds + ' s')

        $r = Invoke-Native $ffmpeg @('-hide_banner', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=3840x2160:rate=30',
            '-t', '5', '-pix_fmt', 'p010le', '-c:v', 'hevc_nvenc', '-profile:v', 'main10', $tmp)
        $tests.hevc10_nvenc_4k = [ordered]@{ ok = ($r.Code -eq 0); seconds = $r.Seconds; error = (First-Line $r.Err) }
        Add-Line ('hevc_nvenc Main10 4K30 x150 frames: ' + $(if ($r.Code -eq 0) { 'PASS' } else { 'FAIL ' + (First-Line $r.Err) }) + '  ' + $r.Seconds + ' s')

        if ((Test-Path $tmp) -and $r.Code -eq 0) {
            # hwdownload fails if frames are not CUDA frames, so a PASS proves real NVDEC decode.
            $r = Invoke-Native $ffmpeg @('-hide_banner', '-v', 'error', '-hwaccel', 'cuda', '-hwaccel_output_format', 'cuda',
                '-i', $tmp, '-vf', 'hwdownload,format=p010le', '-f', 'null', '-')
            $tests.hevc10_nvdec_4k = [ordered]@{ ok = ($r.Code -eq 0); seconds = $r.Seconds; error = (First-Line $r.Err) }
            Add-Line ('NVDEC HEVC Main10 4K decode x150: ' + $(if ($r.Code -eq 0) { 'PASS' } else { 'FAIL ' + (First-Line $r.Err) }) + '  ' + $r.Seconds + ' s')

            $r = Invoke-Native $ffmpeg @('-hide_banner', '-v', 'error', '-i', $tmp, '-f', 'null', '-')
            $tests.hevc10_cpu_decode_4k = [ordered]@{ ok = ($r.Code -eq 0); seconds = $r.Seconds }
            Add-Line ('CPU HEVC Main10 4K decode x150 (comparison): ' + $r.Seconds + ' s')
        }
        Remove-Item -Force -ErrorAction SilentlyContinue $tmp
        $data.gpu_tests = $tests
    }
} else {
    Add-Section 'FFmpeg capabilities'
    Add-Line 'ffmpeg not found on PATH - capability and GPU tests skipped.'
}

# ---------------------------------------------------------------- Fixtures
if ($FixturesDir) {
    Add-Section 'Fixture clips'
    if (-not (Test-Path $FixturesDir)) {
        Add-Line ('Folder not found: ' + (Hide-Personal $FixturesDir))
    } elseif (-not $ffprobe) {
        Add-Line 'ffprobe not found on PATH - cannot read clip metadata.'
    } else {
        $metaDir = Join-Path $OutDir 'ffprobe'
        New-Item -ItemType Directory -Force -Path $metaDir | Out-Null
        $rows = @()
        $files = Get-ChildItem -Path $FixturesDir -Recurse -File |
            Where-Object { $_.Extension -match '^\.(mov|mp4|m4v)$' } | Sort-Object Name
        foreach ($f in $files) {
            $r = Invoke-Native $ffprobe @('-v', 'error', '-show_format', '-show_streams', '-of', 'json', $f.FullName) 120
            if ($r.Code -ne 0) { Add-Line ($f.Name + ': ffprobe FAILED ' + (First-Line $r.Err)); continue }
            $j = $r.Out | ConvertFrom-Json

            # Strip location/GPS tags before saving anything.
            $tagHolders = @($j.format) + @($j.streams)
            foreach ($h in $tagHolders) {
                if ($h -and $h.tags) {
                    foreach ($n in @($h.tags.PSObject.Properties.Name)) {
                        if ($n -match 'location|gps|ISO6709') { $h.tags.PSObject.Properties.Remove($n) }
                    }
                }
            }
            $j | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 -Path (Join-Path $metaDir ($f.BaseName + '.json'))

            $v = $j.streams | Where-Object { $_.codec_type -eq 'video' } | Select-Object -First 1
            $a = $j.streams | Where-Object { $_.codec_type -eq 'audio' } | Select-Object -First 1
            $rot = 0
            if ($v.side_data_list) {
                $rs = $v.side_data_list | Where-Object { $_.rotation -ne $null } | Select-Object -First 1
                if ($rs) { $rot = $rs.rotation }
            }
            if ($rot -eq 0 -and $v.tags -and $v.tags.rotate) { $rot = $v.tags.rotate }
            $dovi = [bool]($v.side_data_list | Where-Object { $_.side_data_type -match 'DOVI' })
            $transfer = switch ($v.color_transfer) {
                'arib-std-b67' { 'HDR-HLG' }
                'smpte2084' { 'HDR-PQ' }
                default { 'SDR(' + $v.color_transfer + ')' }
            }
            $rf = ConvertFrom-Fraction $v.r_frame_rate
            $af = ConvertFrom-Fraction $v.avg_frame_rate
            $vfr = ''
            if ($rf -and $af -and ([math]::Abs($rf - $af) / $rf) -gt 0.005) { $vfr = 'maybe-VFR' }
            $vstreams = @($j.streams | Where-Object { $_.codec_type -eq 'video' }).Count
            $row = [pscustomobject]@{
                file      = $f.Name
                size_mb   = [math]::Round($f.Length / 1MB)
                duration  = [math]::Round([double]$j.format.duration, 2)
                codec     = ($v.codec_name + ' ' + $v.profile)
                pix_fmt   = $v.pix_fmt
                size      = ('' + $v.width + 'x' + $v.height)
                rotation  = $rot
                fps_r     = $(if ($rf) { [math]::Round($rf, 3) } else { '' })
                fps_avg   = $(if ($af) { [math]::Round($af, 3) } else { '' })
                vfr       = $vfr
                transfer  = $transfer
                dolby_vision = $dovi
                video_streams = $vstreams
                audio     = $(if ($a) { $a.codec_name + ' ' + $a.channels + 'ch ' + $a.sample_rate + 'Hz' } else { 'none' })
            }
            $rows += $row
        }
        $rows | Export-Csv -NoTypeInformation -Encoding UTF8 -Path (Join-Path $OutDir 'fixtures.csv')
        $data.fixtures = $rows
        Add-Line ('' + $rows.Count + ' clip(s) read. Per-clip metadata (location tags removed): ' + (Hide-Personal $metaDir))
        foreach ($row in $rows) {
            Add-Line ($row.file + ' | ' + $row.duration + 's | ' + $row.codec + ' ' + $row.pix_fmt + ' | ' + $row.size +
                ' rot' + $row.rotation + ' | fps ' + $row.fps_r + '/' + $row.fps_avg + ' ' + $row.vfr + ' | ' + $row.transfer +
                $(if ($row.dolby_vision) { ' DoVi' } else { '' }) + ' | v-streams ' + $row.video_streams + ' | ' + $row.audio + ' | ' + $row.size_mb + ' MB')
        }
    }
}

# ---------------------------------------------------------------- Write out
$txt = Join-Path $OutDir 'probe-report.txt'
$json = Join-Path $OutDir 'probe-report.json'
$report | Set-Content -Encoding UTF8 -Path $txt
$data | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 -Path $json
$report | ForEach-Object { Write-Output $_ }
Write-Output ''
Write-Output ('Report saved: ' + (Hide-Personal $txt))
Write-Output 'Paste the contents of probe-report.txt back into the chat.'
