$ErrorActionPreference='Stop'
[Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Set-Location -LiteralPath $PSScriptRoot
$Out = '../../release/portal/motion'
New-Item -ItemType Directory -Path $Out -Force | Out-Null
foreach($Scene in 'bakery','cider','cake') {
    $Gif = "$Scene-720.gif"
    $Still = "$Scene/000.png"
    $Probe = ffprobe -v error -threads 1 -show_entries "stream=codec_type,width,height,duration,nb_read_frames" -count_frames -of json $Gif | ConvertFrom-Json
    $Stream=$Probe.streams[0]
    if ($Probe.streams.Count -ne 1 -or $Stream.codec_type -ne 'video' -or $Stream.width -ne 720 -or $Stream.height -ne 360 -or $Stream.duration -ne '4.800000' -or $Stream.nb_read_frames -ne '60') {throw "Invalid stream for $Scene"}
    if ((Get-FileHash $Still).Hash -ne (Get-FileHash "$Scene/060.png").Hash) { throw "Broken loop for $Scene" }
    if ((Get-Item $Gif).Length -gt 3000000) {throw "Large file $Gif"}
    $Bytes = [IO.File]::ReadAllBytes((Resolve-Path $Gif))
    if (-not [Text.Encoding]::ASCII.GetString($Bytes,0,1024).Contains("NETSCAPE2.0" + [char]3 + [char]1 + [char]0 + [char]0)) {throw "No infinite loop for $Gif"}
    Copy-Item -LiteralPath $Gif -Destination "$Out/$Scene.gif"
    Copy-Item -LiteralPath $Still -Destination "$Out/$Scene.png"
}
Get-ChildItem -File $Out | Select-Object Name,Length
