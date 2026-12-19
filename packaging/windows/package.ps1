param([Parameter(Mandatory)]$Publish,[Parameter(Mandatory)]$Project,[Parameter(Mandatory)]$Manifest,[Parameter(Mandatory)][string]$Base)
$ErrorActionPreference='Stop'
if ($Base -cnotmatch '^mcr.microsoft.com/dotnet/framework/aspnet@sha256:[0-9a-f]{64}$') {throw 'Supply approved LTSC2022 digest'}
$ctx=Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$site=New-Item -Type Directory -Path "$ctx\site"
Copy-Item "$PSScriptRoot\Dockerfile","$PSScriptRoot\start.ps1" $ctx
foreach ($row in Import-Csv $Manifest) {
 $p=$row.Path
 if ($p -notmatch '^[a-z0-9_ .\\/-]+$' -or $p -match '(^[\\/]|\.\.|(^|[\\/])(App_Data|obj|Properties)([\\/]|$)|^Web\.config$|\.(cs|pdb|licx|pfx|key|sql|pdf|zip|bak|publishsettings)$)') {throw "Review path $p"}
 $src=Join-Path $Publish $p
 if ((Get-FileHash -LiteralPath $src).Hash -ne $row.SHA256) {throw "Hash mismatch $p"}
 $dst=Join-Path $site.FullName $p
 New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
 Copy-Item -LiteralPath $src -Destination $dst
}
if (Test-Path "$ctx\site\Web.config") {throw 'Root config forbidden'}
& "$PSScriptRoot\audit.ps1" -Site $site.FullName -Project $Project
$tag='rxwebreport:0.1.0-rc1-b358090'
docker build --build-arg "BASE=$Base" --label "org.opencontainers.image.revision=b35809019ec4be8f1d0cd56e294eea72fc8b92a2" -t $tag $ctx
if ($LASTEXITCODE) {throw 'Build failed'}
Write-Output "Private staging directory $ctx"
