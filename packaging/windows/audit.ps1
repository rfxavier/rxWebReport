param([Parameter(Mandatory)][string]$Site,[Parameter(Mandatory)][string]$Project)
$ErrorActionPreference='Stop'
$bin=Join-Path $Site bin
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
