<#
Build the debug APK, install it on the phone over wireless adb and launch it.
Usage (from android/):
  .\deploy.ps1                      # reuse the connected device or find it via mDNS
  .\deploy.ps1 -Target 10.1.2.3:41234
  .\deploy.ps1 -Pair 10.1.2.3:37000 -Code 123456 -Target 10.1.2.3:41234
  .\deploy.ps1 -NoBuild
#>
param(
  [string]$Target,
  [string]$Pair,
  [string]$Code,
  [switch]$NoBuild
)
$ErrorActionPreference = 'Stop'
$pkg = 'co.edu.unal.cultivos'
$stateFile = Join-Path $PSScriptRoot '.last-device'

function Get-Online {
  adb devices | Select-String '\tdevice$' | ForEach-Object { ($_ -split "`t")[0] }
}

if ($Pair) { adb pair $Pair $Code }
if (-not $Target -and (Test-Path $stateFile)) { $last = Get-Content $stateFile }

$online = @(Get-Online)
if ($Target) {
  adb connect $Target | Out-Host
} elseif ($online.Count -eq 0) {
  $svc = adb mdns services | Select-String '_adb-tls-connect' | Select-Object -First 1
  if ($svc) {
    $addr = ($svc.Line -split '\s+')[-1]
    adb connect $addr | Out-Host
  } elseif ($last) {
    adb connect $last | Out-Host
  }
}

$online = @(Get-Online)
if ($online.Count -eq 0) { throw 'No device connected. Pass -Target IP:port (Wireless debugging screen).' }
$serial = $online[0]
if ($serial -match ':\d+$') { Set-Content -Path $stateFile -Value $serial -Encoding ascii }

if (-not $NoBuild) {
  & "$PSScriptRoot\gradlew.bat" -p $PSScriptRoot assembleDebug --console=plain -q
  if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
}
adb -s $serial install -r "$PSScriptRoot\app\build\outputs\apk\debug\app-debug.apk"
adb -s $serial shell monkey -p $pkg -c android.intent.category.LAUNCHER 1 | Out-Null
Write-Host "Installed and launched on $serial"
