param([Parameter(Mandatory)][string]$Site,[Parameter(Mandatory)][string]$Project)
$ErrorActionPreference='Stop'
$bin=Join-Path $Site bin
$snPath=(Get-Command sn.exe -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (!$snPath) {
 $snPath=Get-ChildItem 'C:\Program Files (x86)\Microsoft SDKs\Windows\*\bin\NETFX * Tools\sn.exe' |
    Select-Object -Last 1 -ExpandProperty FullName
}
if (!$snPath) {throw 'Install the .NET Framework SDK on the build machine or use a Developer PowerShell with sn.exe'}
$assemblies=@(Get-ChildItem $bin -Filter DevExpress*.dll -File)
if ($assemblies.Count -ne 39) {throw 'Review changed runtime inventory'}
foreach ($item in $assemblies) {
 $identity=[Reflection.AssemblyName]::GetAssemblyName($item.FullName)
 if ($identity.Version.ToString() -ne '21.1.5.0' -or $identity.FullName -notmatch 'PublicKeyToken=b88d1754d700e49a$') {throw $item.Name}
 & $snPath -q -vf $item.FullName
 if ($LASTEXITCODE) {throw "Strong-name verification failed for $($item.Name)"}
}
[xml]$xml=Get-Content -Raw $Project
$refs=@($xml.Project.ItemGroup.Reference | Where-Object {$_.Include -like 'DevExpress.*'})
if ($refs.Count -ne 30) {throw 'Unexpected project'}
function CheckDx($id) {
 if ($id.Name -notlike 'DevExpress.*') {return}
 if ($id.Version.ToString() -ne '21.1.5.0' -or $id.Name -match '\.Design(\.|$)') {throw $id.Name}
 $path=Join-Path $bin ($id.Name+'.dll')
 if ([Reflection.AssemblyName]::GetAssemblyName($path).FullName -ne $id.FullName) {throw $path}
}
foreach ($r in $refs) { CheckDx ([Reflection.AssemblyName]::new($r.Include)) }
if (!(Test-Path "$bin\rxWebReport.dll")) {throw 'No app DLL'}
foreach ($file in Get-ChildItem $bin -Filter *.dll) {
 $asm=[Reflection.Assembly]::ReflectionOnlyLoadFrom($file.FullName)
 CheckDx $asm.GetName()
 foreach ($id in $asm.GetReferencedAssemblies()) {
  CheckDx $id
  if (!(Test-Path (Join-Path $bin ($id.Name+'.dll')))) {Write-Output "Verify framework/GAC or binding redirect: $($id.FullName)"}
 }
}
