# 피클 수업 슬라이드 - 이 PC 안에서만 도는 작은 웹 서버 (유튜브 슬라이드 안 재생용)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$page = (Get-ChildItem -Path $root -Filter 'START_*.html' | Select-Object -First 1).Name
$listener = $null; $port = 0
foreach ($p in 8765..8785) {
  try { $l = New-Object System.Net.HttpListener; $l.Prefixes.Add("http://localhost:$p/"); $l.Start(); $listener = $l; $port = $p; break } catch { }
}
if (-not $listener) { Write-Host '서버를 열 수 없습니다. HTML 파일을 직접 여세요.'; Start-Sleep 10; exit }
$url = "http://localhost:$port/$([Uri]::EscapeDataString($page))"
$opened = $false
foreach ($b in @('chrome', 'msedge')) {
  try { Start-Process $b -ArgumentList @('--new-window', '--start-fullscreen', '--autoplay-policy=no-user-gesture-required', $url) -ErrorAction Stop; $opened = $true; break } catch { }
}
if (-not $opened) { Start-Process $url }
Write-Host "슬라이드 서버 실행 중: $url"
Write-Host '강의가 끝나면 이 창을 닫으세요.'
$mime = @{ '.html'='text/html; charset=utf-8'; '.js'='application/javascript'; '.css'='text/css'; '.png'='image/png'; '.jpg'='image/jpeg'; '.svg'='image/svg+xml'; '.mp4'='video/mp4'; '.otf'='font/otf'; '.woff2'='font/woff2' }
$chunk = 4MB
while ($listener.IsListening) {
  $ctx = $listener.GetContext(); $res = $ctx.Response; $fs = $null
  try {
    $rel = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath.TrimStart('/'))
    if ($rel -eq '') { $rel = $page }
    $full = [IO.Path]::GetFullPath((Join-Path $root $rel))
    if (-not $full.StartsWith($root) -or -not (Test-Path -LiteralPath $full -PathType Leaf)) { $res.StatusCode = 404; $res.Close(); continue }
    $ext = [IO.Path]::GetExtension($full).ToLower()
    if ($mime.ContainsKey($ext)) { $res.ContentType = $mime[$ext] } else { $res.ContentType = 'application/octet-stream' }
    $res.Headers.Add('Accept-Ranges', 'bytes')
    $fs = [IO.File]::Open($full, 'Open', 'Read', 'ReadWrite')
    $len = $fs.Length; $start = [int64]0; $end = $len - 1
    $range = $ctx.Request.Headers['Range']
    if ($range -and $range -match 'bytes=(\d*)-(\d*)') {
      if ($matches[1] -ne '') { $start = [int64]$matches[1] }
      if ($matches[2] -ne '') { $end = [int64]$matches[2] }
      if ($end -ge $len) { $end = $len - 1 }
      if ($end - $start + 1 -gt $chunk) { $end = $start + $chunk - 1 }
      $res.StatusCode = 206
      $res.Headers.Add('Content-Range', "bytes $start-$end/$len")
    }
    $count = $end - $start + 1
    $res.ContentLength64 = $count
    [void]$fs.Seek($start, 'Begin')
    $buf = New-Object byte[] 65536
    while ($count -gt 0) {
      $want = [int][Math]::Min([int64]$buf.Length, $count)
      $n = $fs.Read($buf, 0, $want); if ($n -le 0) { break }
      $res.OutputStream.Write($buf, 0, $n); $count -= $n
    }
    $res.Close()
  } catch { try { $res.Abort() } catch { } }
  finally { if ($fs) { $fs.Close() } }
}
