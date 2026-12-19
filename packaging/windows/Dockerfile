# escape=`
ARG BASE
FROM ${BASE}
SHELL ["powershell.exe","-NoProfile","-Command"]
RUN $ErrorActionPreference='Stop'; Import-Module WebAdministration; Set-ItemProperty 'IIS:\Sites\Default Web Site' physicalPath C:\site; Set-ItemProperty IIS:\AppPools\DefaultAppPool enable32BitAppOnWin64 $false
COPY site/ C:/site/
COPY start.ps1 C:/start.ps1
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s CMD if ((Get-Service W3SVC).Status -ne 'Running') {exit 1}; if (!(Test-NetConnection localhost -Port 80 -InformationLevel Quiet)) {exit 1}
ENTRYPOINT ["powershell.exe","-NoProfile","-File","C:\\start.ps1"]
