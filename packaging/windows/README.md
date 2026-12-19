# rxWebReport Windows candidate 0.1.0-rc1

Windows Release compilation passed. Windows container and offline import tests passed. Production approval remains open. Keep all staging private. Only the files in this kit are candidates for a dedicated packaging branch after review.

## Evidence and risk

Public rfxavier/rxWebReport master b35809019ec4be8f1d0cd56e294eea72fc8b92a2 is one AnyCPU Web Forms project targeting 4.6.1 with InProc sessions. Web.config uses authentication None and Startup leaves ConfigureAuth commented out. Confirm IIS and proxy policy, TLS, path prefix, cookie keys, session affinity and anonymous status per route before exposing a listener. Preserve the original URL externally. Do not assume authorization from a cookie middleware registration.

Treat public credential literals as compromised. Have their owner rotate them and review access. Never run unmodified source or reuse original config values. MySql.Data 6.10.9 and six active connection assignments require isolated fixtures. Deny outbound traffic except approved test services, including during startup. Review MQTT settings and all other endpoints. The project declares 30 DevExpress 21.1.5.0 references and licenses.licx. The archive scan found no explicit DllImport in web C# files. Native dependencies, fonts (including Arial in both designers), GAC differences and actual storage remain unverified.

Linux evidence: stage.prepare ran on the pinned project and dataObjClasses from the public archive and emitted six keys. Python with PyMuPDF 1.26.6 ran test_local.py against a loopback mock. All three URL and PDF checks passed with one synthetic accented page each. Trailing HTML was rejected. Repeated on Windows with PyMuPDF 1.26.7. The test laptop was upgraded from Windows 11 Home to Pro. See Windows evidence below. No Windows image or production deployment.

## Private Windows build

1. Confirm licensed Windows Server 2022 x64, supported Windows container engine with Docker CLI, isolation and matching host build against [Microsoft compatibility](https://learn.microsoft.com/en-us/virtualization/windowscontainers/deploy-containers/version-compatibility). Verify [image terms](https://learn.microsoft.com/virtualization/windowscontainers/images-eula) and applicable DevExpress 21.1 license before transfer. Resolve mcr.microsoft.com/dotnet/framework/aspnet:4.8.1-windowsservercore-ltsc2022 on the approved Windows host and record RepoDigests, OS version and engine. This is a candidate in-place runtime. Retain the original target and verify application compatibility.
2. On an isolated licensed builder use VS 2019 Web Build Tools, .NET 4.6.1 targeting pack, NuGet, Python 3 and Windows PowerShell 5.1. Use a disposable clean git checkout at the SHA above. Run python stage.py C:\src outside it. Review the diff. Add all emitted keys as connectionStrings in a separate private runtime Web.config using approved nonproduction values. Preserve required sections, providers, modules and redirects, disable debug and sanitize every setting. Never include the root config in the build context. Review nested configs too.
3. From C:\src in Developer PowerShell run the following with an approved package source and fresh private output. Stop on each failure. Supply only verified runtime DLLs in C:\approved. Never copy a developer install or the whole GAC.

       msbuild rxWebReport\rxWebReport.csproj /t:Restore /p:RestorePackagesConfig=true /p:RestoreRepositoryPath=C:\src\packages
       msbuild rxWebReport\rxWebReport.csproj /p:Configuration=Release /p:Platform=AnyCPU /p:ReferencePath=C:\approved /p:DeployOnBuild=true /p:WebPublishMethod=Package /v:diagnostic > C:\private\build.log

4. Review ResolveAssemblyReference in the private log and compare against an approved legacy assembly inventory. Check redirected versions, native bitness, ASP.NET dynamic compilation, licenses and all loaded modules on a clean host. Resolve every missing reference before release. audit.ps1 checks top-level managed bin DLLs and exact direct and transitive DevExpress identities there. Native DLLs there require separate review and may stop the audit. Verify redistributability individually. Scan published contents including embedded resources, assemblies and configs for secrets and data. Create a separately reviewed CSV with Path,SHA256 for approved relative files only. Include required nested configs, markup, assets and compiler support files. Run from the kit directory with $base set to the approved repository digest.

       .\package.ps1 C:\src\rxWebReport\obj\Release\Package\PackageTmp C:\src\rxWebReport\rxWebReport.csproj C:\private\approved.csv $base

5. Use a dedicated runtime folder containing only Web.config. It is copied into the disposable container layer on startup. Protect that layer and never commit it. Confirm app pool read access, ASP.NET temp writes and any required durable mounts with least privilege. Confirm root hosting and x64. Test inside an isolated network before enabling any external route.

       $tag='rxwebreport:0.1.0-rc1-b358090'
       docker run -d --name rx-test --isolation=hyperv --network=none --mount type=bind,source=C:\runtime,target=C:\runtime,readonly $tag
       docker inspect --format '{{.State.Health.Status}}' rx-test

## Acceptance and offline handoff

Service and TCP health alone are insufficient. Verify port binding support and isolation first. Use an approved HTTPS test proxy for authenticated requests. Run python smoke.py https://approved-test-base fixture.json evidence-new with a fresh output directory. Use a private JSON object keyed by Bacio, DadosSensor and JaSaude. Each value has query with item, dataInicial and dataFinal (yyyy-MM-dd), plus required grupo, host, limits and other sensor inputs where applicable, and expect as a nonempty list of known text values. Supply anonymousStatus for protected routes and inject TEST_HEADERS as a private JSON header object via a secret manager. Run separately for different policies. The checker follows only the same-origin 301 that removes .aspx and retains the exact query. Validate login and denial behavior independently.

Repeat on approved legacy IIS using the same data and separate credentials. Compare page counts, extracted values, fonts, accents, charts and rendered PNGs. Check JaSaude attachment timestamp and actual WinForms download if used. Preserve private results. Confirm restart behavior and no unintended endpoints. Only after acceptance and licensing review export to a fresh private destination.

    docker save -o rxwebreport-0.1.0-rc1.tar $tag
    (Get-FileHash rxwebreport-0.1.0-rc1.tar -Algorithm SHA256).Hash | Set-Content rxwebreport-0.1.0-rc1.sha256

Stop on any nonzero exit. Record image ID, base digest, source and kit hashes, approved manifest and test evidence. On an isolated matching target compare Get-FileHash with the trusted checksum before docker load -i rxwebreport-0.1.0-rc1.tar. Verify image ID and repeat startup and acceptance on an alternate port. Keep prior image, config and IIS route available. For an approved future cutover drain sessions first. On regression restore the previous route and matching config, retest all three paths and isolate the failed instance. No rollout is authorized here.

## Windows build notes

The pinned source omits Properties\licenses.licx. Before step 3 use .\components.ps1 C:\src\rxWebReport C:\approved from this kit on a licensed developer workstation only. Supply the approved development reference directory to both components.ps1 and MSBuild ReferencePath. This creates a list of component names for the standard Microsoft license compiler. It neither grants rights nor checks entitlement. Verify the component list and licensing with the owner. Never copy the reference folder into the image.

The VS 2019 test restored 72 packages and matched 30 direct DevExpress identities. The Release package staging tree contained 194 top-level bin DLLs including 39 DevExpress 21.1.5.0 DLLs. Reflection inspection found no unmatched DevExpress identity in that set. MSB3247 conflicts and six CS0168 warnings need review. Verify framework and native dependencies on a clean Windows container. Staging clears appSettings and connectionStrings before compilation. The intermediate Web Deploy ZIP still requires sensitive content review. Never distribute it. Only use an independently approved manifest after sanitization.

## IIS Express integration evidence

On Windows x64 the published site ran in IIS Express with an isolated MySQL 8.0 fixture on loopback, empty alarm tables and 24 hourly humidity values cycling from 52 to 55. No production connections. Use item REG-01APQ-Umidade with ISO dates 2026-01-01 and 2026-01-02. For both relDadosSensor endpoints use grupo Fixture, host REG-Fixture, triggertag fixture, limiteinferior 30 and limitesuperior 80. Set expect to ["REG-01APQ","52","53","54","55"]. The successful anonymous requests each followed one FriendlyUrls 301 to an extensionless HTTP 200 application/pdf response.

- Bacio and DadosSensor each returned inline DadosSensor.pdf, five pages.
- JaSaude returned a three-page attachment with the expected timestamp pattern. The original download appended 585 HTML bytes after EOF. Staging keeps the page directive and removes the static HTML. All three now pass strict PDF framing, parsing, rendering and expected text checks.
- Comparing the first successful runs before and after the markup fix, every non-cover page rendered pixel-identically. Arial and Arial Bold were present. Accented text and vector drawing content were detected. This is a local regression check only.
- A separate .NET Framework HttpClient.GetByteArrayAsync check using the same start and end date as the desktop download logic returned a parseable three-page PDF containing the fixture value. The desktop application itself was not run.

Confirm the intended authentication boundary before any exposure. A proxy, Windows authentication and legacy permissions were not tested. The clean container run is documented below. An approved legacy comparison remains open.

## Container verification for 0.1.0-rc1

See [HANDOFF.md](HANDOFF.md) for import, verification, runtime injection and rollback. The archive and runtime template are private. The base manifest was mcr.microsoft.com/dotnet/framework/aspnet@sha256:ee71b967edbbd8289df4a3356bc4d9201259df1014c013c6ad810762357c5ee2. The Docker context contained two packaging files and 257 reviewed site files. For a new build run the following from this folder before package.ps1, using the approved staged publish tree. Review the generated CSV independently before treating it as the approved manifest.

    python manifest.py C:\src\rxWebReport\obj\Release\Package\PackageTmp C:\src\rxWebReport C:\private\candidate.csv

Use a licensed source for every dependency. The first container rejected a DevExpress.Data assembly with HRESULT 0x80131045. Even matching identity strings do not establish validity. A vendor-signed .NET Framework runtime with the same assembly version 21.1.5.0 and file version 21.1.5.21260 resolved this in isolated staging. Verify the publisher and run sn.exe -vf before accepting any replacement. The audit now checks all 39 runtime signatures before packaging. Use Windows PowerShell 5.1 with the .NET Framework SDK for the reflection audit. Never disable signature verification.

The exported image reloaded with its original ID. All 17 layer digests and all 257 site file hashes matched. A fresh Hyper-V isolated container passed the same tests as the original with a synthetic, loopback-only MySQL 8.0 fixture. Each request returned a same-origin 301 then HTTP 200 application/pdf. Bacio and DadosSensor returned five pages each. Humidity and temperature each returned three pages. A single comma-separated temperature and humidity request with equal start and end dates returned six pages, temperature first. The server used the expected timestamped attachment name. The non-cover pages rendered identically before and after reload. Server Core substituted Lucida Console for Arial, changing title wrapping and chart spacing compared with local IIS Express. Accents and expected sensor values remained present. This is a laptop acceptance candidate. Target-host, production identity, tray-client and legacy IIS parity remain open.

| Tested URL path | PDF response |
| --- | --- |
| /frmAgyliti/Bacio/relDadosSensor.aspx | Inline DadosSensor.pdf |
| /frmAgyliti/DadosSensor/relDadosSensor.aspx | Inline DadosSensor.pdf |
| /frmAgyliti/JaSaude/DownloadSalasTempHR.aspx | Attachment JaSaudeSalasTempHR_yyyyMMdd_HHmmss.pdf |
