<# : FamHawaii Set Server IP - double click this file
@echo off
set "FH_BAT=%~f0"
set "FH_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -STA -Command "iex ([IO.File]::ReadAllText($env:FH_BAT,[Text.Encoding]::UTF8))"
if errorlevel 1 pause
exit /b
#>
# ---------------- PowerShell part ----------------
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$cp874 = [Text.Encoding]::GetEncoding(874)

function Find-ClientDir([string]$start) {
  $cands = @($start, (Join-Path $start 'client_game'), (Split-Path $start -Parent))
  foreach ($c in $cands) { if ($c -and (Test-Path (Join-Path $c 'Bin\Nksp.exe'))) { return (Resolve-Path $c).Path } }
  $hit = Get-ChildItem -Path $start -Recurse -Filter 'Nksp.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($hit) { return (Split-Path (Split-Path $hit.FullName -Parent) -Parent) }
  return $null
}

# ---- sl.dta (client login list) : chained DTA, key 0 ----
function Read-SlIp([string]$path) {
  try {
    $d = [IO.File]::ReadAllBytes($path); $bk = [int]$d[10]; $bytes = New-Object byte[] ($d.Length - 19)
    for ($i = 19; $i -lt $d.Length; $i++) { $bytes[$i-19] = [byte](($d[$i] - $bk) -band 255); $bk = [int]$d[$i] }
    $parts = $cp874.GetString($bytes).Split(' ')
    if ($parts.Length -ge 3) { return @($parts[1], $parts[2]) }
  } catch {}
  return @('', '4001')
}
function Write-Sl([string]$path, [string]$ip, [int]$port) {
  $raw = $cp874.GetBytes("FamHawaii $ip $port 1000 0")
  $out = New-Object System.Collections.Generic.List[byte]
  $out.AddRange([byte[]](0,0,0,0,0,0)); $out.AddRange([BitConverter]::GetBytes([uint32]0)); $out.Add([byte]0)
  $out.AddRange([BitConverter]::GetBytes([uint32]1))
  $out.AddRange([BitConverter]::GetBytes([uint32](1 + $raw.Length)))
  $bk = 0
  foreach ($v in $raw) { $bk = ($v + $bk) -band 255; $out.Add([byte]$bk) }
  [IO.File]::WriteAllBytes($path, $out.ToArray())
}

# ---- lccnct.dta (launcher LC.exe) : keep 19-byte header, re-encode text ----
function Update-Lccnct([string]$path, [string]$ip) {
  if (-not (Test-Path $path)) { return $false }
  $d = [IO.File]::ReadAllBytes($path)
  if ($d.Length -lt 20) { return $false }
  $bk = [int]$d[10]; $bytes = New-Object byte[] ($d.Length - 19)
  for ($i = 19; $i -lt $d.Length; $i++) { $bytes[$i-19] = [byte](($d[$i] - $bk) -band 255); $bk = [int]$d[$i] }
  $txt = $cp874.GetString($bytes)
  if ($txt -notmatch '^https?://[^/,]+/') { return $false }      # not the launcher file -> leave it
  $new = [regex]::Replace($txt, '^(https?://)([^/:,]+)', ('${1}' + $ip))
  $out = New-Object System.Collections.Generic.List[byte]
  for ($i = 0; $i -lt 19; $i++) { $out.Add($d[$i]) }
  $bk = [int]$d[10]
  foreach ($v in $cp874.GetBytes($new)) { $bk = ($v + $bk) -band 255; $out.Add([byte]$bk) }
  [IO.File]::WriteAllBytes($path, $out.ToArray())
  return $true
}

$client = Find-ClientDir $env:FH_DIR.TrimEnd('\')
if (-not $client) {
  $fb = New-Object System.Windows.Forms.FolderBrowserDialog
  $fb.Description = 'เลือกโฟลเดอร์เกม (โฟลเดอร์ที่มี Bin\Nksp.exe)'
  if ($fb.ShowDialog() -ne 'OK') { exit }
  $client = Find-ClientDir $fb.SelectedPath
  if (-not $client) { [Windows.Forms.MessageBox]::Show('ไม่พบ Bin\Nksp.exe ในโฟลเดอร์นี้', 'FamHawaii') | Out-Null; exit }
}
$sl = Join-Path $client 'sl.dta'
$cur = Read-SlIp $sl
if (-not $cur[0]) { $cur = Read-SlIp (Join-Path $client 'Bin\sl.dta') }

# ---------------- GUI ----------------
$f = New-Object Windows.Forms.Form
$f.Text = 'FamHawaii - ตั้งค่า IP เซิร์ฟเวอร์'; $f.Size = New-Object Drawing.Size(460, 270)
$f.StartPosition = 'CenterScreen'; $f.FormBorderStyle = 'FixedDialog'; $f.MaximizeBox = $false
$font = New-Object Drawing.Font('Tahoma', 10)
$f.Font = $font

$l1 = New-Object Windows.Forms.Label; $l1.Text = "IP ปัจจุบัน:  " + $cur[0] + "  (พอร์ต " + $cur[1] + ")"
$l1.Location = '20,15'; $l1.Size = '410,22'; $f.Controls.Add($l1)
$l2 = New-Object Windows.Forms.Label; $l2.Text = 'ใส่ IP หรือชื่อโดเมนของเซิร์ฟเวอร์ใหม่:'
$l2.Location = '20,45'; $l2.Size = '410,22'; $f.Controls.Add($l2)
$tb = New-Object Windows.Forms.TextBox; $tb.Text = $cur[0]; $tb.Location = '20,70'; $tb.Size = '300,26'; $f.Controls.Add($tb)
$lp = New-Object Windows.Forms.Label; $lp.Text = 'พอร์ต'; $lp.Location = '330,73'; $lp.Size = '45,22'; $f.Controls.Add($lp)
$tp = New-Object Windows.Forms.TextBox; $tp.Text = $cur[1]; $tp.Location = '375,70'; $tp.Size = '55,26'; $f.Controls.Add($tp)

$bLocal = New-Object Windows.Forms.Button; $bLocal.Text = 'เครื่องนี้ (127.0.0.1)'; $bLocal.Location = '20,108'; $bLocal.Size = '200,30'
$bLocal.Add_Click({ $tb.Text = '127.0.0.1' }); $f.Controls.Add($bLocal)

$l3 = New-Object Windows.Forms.Label; $l3.ForeColor = 'Gray'; $l3.Location = '20,145'; $l3.Size = '410,40'
$l3.Text = 'จะแก้ไฟล์ sl.dta, Bin\sl.dta และ lccnct.dta (ตัวเปิดเกม)' + "`r`n" + 'สำรองไฟล์เดิมไว้ในโฟลเดอร์ FamHawaii_IP_backup'
$f.Controls.Add($l3)

$bOk = New-Object Windows.Forms.Button; $bOk.Text = 'บันทึก'; $bOk.Location = '230,190'; $bOk.Size = '95,32'; $f.Controls.Add($bOk)
$bNo = New-Object Windows.Forms.Button; $bNo.Text = 'ยกเลิก'; $bNo.Location = '335,190'; $bNo.Size = '95,32'
$bNo.Add_Click({ $f.Close() }); $f.Controls.Add($bNo)
$f.AcceptButton = $bOk; $f.CancelButton = $bNo

$bOk.Add_Click({
  $ip = $tb.Text.Trim(); $port = 0
  if ($ip -notmatch '^[A-Za-z0-9.\-]+$' -or $ip.Length -lt 3) { [Windows.Forms.MessageBox]::Show('IP ไม่ถูกต้อง เช่น 103.12.34.56', 'FamHawaii') | Out-Null; return }
  if (-not [int]::TryParse($tp.Text.Trim(), [ref]$port) -or $port -lt 1 -or $port -gt 65535) { [Windows.Forms.MessageBox]::Show('พอร์ตไม่ถูกต้อง (ปกติ 4001)', 'FamHawaii') | Out-Null; return }
  try {
    $bak = Join-Path $client 'FamHawaii_IP_backup'
    if (-not (Test-Path $bak)) {
      New-Item -ItemType Directory -Force -Path (Join-Path $bak 'Bin') | Out-Null
      foreach ($r in @('sl.dta', 'Bin\sl.dta', 'lccnct.dta')) { $s = Join-Path $client $r; if (Test-Path $s) { Copy-Item $s (Join-Path $bak $r) -Force } }
    }
    Write-Sl (Join-Path $client 'sl.dta') $ip $port
    Write-Sl (Join-Path $client 'Bin\sl.dta') $ip $port
    $lc = Update-Lccnct (Join-Path $client 'lccnct.dta') $ip
    $msg = "บันทึกแล้ว`r`n`r`nเซิร์ฟเวอร์: $ip`:$port"
    if ($lc) { $msg += "`r`nตัวเปิดเกม (LC.exe): อัปเดตแล้ว" }
    [Windows.Forms.MessageBox]::Show($msg, 'FamHawaii') | Out-Null
    $f.Close()
  } catch {
    [Windows.Forms.MessageBox]::Show("บันทึกไม่ได้: " + $_.Exception.Message + "`r`n(ลองคลิกขวา > Run as administrator)", 'FamHawaii') | Out-Null
  }
})
[void]$f.ShowDialog()
