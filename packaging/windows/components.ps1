param([string]$App,[string]$Dx)
$ErrorActionPreference='Stop'
$dst=Join-Path $App 'Properties\licenses.licx'
if(Test-Path $dst){throw 'Preserve existing license input'}
[xml]$project=Get-Content -Raw (Join-Path $App rxWebReport.csproj)
$types=@{
 'DevExpress.XtraReports.v21.1'=@('DevExpress.XtraReports.UI.XtraReport','DevExpress.XtraReports.UI.XRChart')
 'DevExpress.Dashboard.v21.1.Web.WebForms'=@('DevExpress.DashboardWeb.ASPxDashboard')
 'DevExpress.Web.v21.1'=@('DevExpress.Web.ASPxGridView')
 'DevExpress.Web.ASPxTreeList.v21.1'=@('DevExpress.Web.ASPxTreeList.ASPxTreeList')
}
$entries=foreach($ref in $project.Project.ItemGroup.Reference){
 if($ref.Include -notlike 'DevExpress.*'){continue}
 $id=[Reflection.AssemblyName]::new($ref.Include)
 $path=Join-Path $Dx ($id.Name+'.dll')
 $actual=[Reflection.AssemblyName]::GetAssemblyName($path)
 if($actual.FullName -ne $id.FullName -or $actual.Version.ToString() -ne '21.1.5.0'){throw $path}
 foreach($name in $types[$id.Name]){"$name, $($actual.FullName)"}
}
$unique=@($entries | Sort-Object -Unique)
if($unique.Count -ne 5){throw "Verify component names ($($unique.Count))"}
$unique | Set-Content -Encoding ASCII $dst
