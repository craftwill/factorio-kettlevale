param([string[]]$Scenes=@('bakery','cider','cake'),[int]$Width=720,[string]$Dither="bayer:bayer_scale=4")
$ErrorActionPreference='Stop'
[Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Set-Location -LiteralPath $PSScriptRoot
function Wait-FrameBudget {
    while ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 4100000) { Start-Sleep -Seconds 4 }
}
foreach($Scene in $Scenes) {
  if ((Get-FileHash "$Scene/000.png").Hash -ne (Get-FileHash "$Scene/060.png").Hash) { throw "Broken loop for $Scene" }
  $Prefix="$Scene-$Width"
  $Scale="trim=end_frame=60,scale=$Width`:-2:flags=lanczos"
  Wait-FrameBudget
  ffmpeg -loglevel error -nostdin -threads 1 -filter_threads 1 -framerate 25/2 -i "$Scene/%03d.png" -vf "$Scale,palettegen=stats_mode=full" -frames:v 1 -threads 1 -y "$Prefix-palette.png"
  if ($LASTEXITCODE -ne 0){throw "Palette failed"}
  Wait-FrameBudget
  ffmpeg -loglevel error -nostdin -threads 1 -filter_complex_threads 1 -framerate 25/2 -i "$Scene/%03d.png" -i "$Prefix-palette.png" -filter_complex "[0:v]$Scale[sc];[sc][1:v]paletteuse=dither=$Dither`:diff_mode=rectangle" -loop 0 -an -threads 1 -y "$Prefix.gif"
  if ($LASTEXITCODE -ne 0){throw "Encoding failed"}
  ffprobe -v error -select_streams v:0 -count_frames -show_entries "stream=width,height,duration,nb_read_frames:format=size" "$Prefix.gif"
  if ($LASTEXITCODE -ne 0){throw "Verification failed"}
  ffmpeg -loglevel error -nostdin -threads 1 -filter_threads 1 -i "$Prefix.gif" -vf "select=not(mod(n\,6)),scale=336:-2:flags=lanczos,tile=2x5" -frames:v 1 -threads 1 -y "$Prefix-check.png"
  if ($LASTEXITCODE -ne 0){throw "Sheet failed"}
}
