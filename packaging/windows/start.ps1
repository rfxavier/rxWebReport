$ErrorActionPreference='Stop'
Copy-Item C:\runtime\Web.config C:\site\Web.config -ErrorAction Stop
& C:\ServiceMonitor.exe w3svc
exit $LASTEXITCODE
