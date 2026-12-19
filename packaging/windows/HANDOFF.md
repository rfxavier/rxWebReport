# rxWebReport 0.1.0-rc1 | Windows IIS handoff

The private laptop package passed isolated container tests before and after import. No production deployment occurred. Do not expose this candidate publicly. Review the font difference, authentication, licenses, target host and rollback plan before release.

## Import and verify

Use a licensed, patched Windows Server 2022 x64 host with an approved Windows container runtime supporting the Docker CLI. Confirm compatible isolation, available disk and memory before importing. The laptop test used Hyper-V isolation on Windows 11 Pro, Docker Desktop 4.69.0 and Windows Engine 29.4.0. The destination OS and engine were not supplied. Do not install Desktop on Windows Server. Check [Windows compatibility](https://learn.microsoft.com/en-us/virtualization/windowscontainers/deploy-containers/version-compatibility) and [Microsoft image terms](https://learn.microsoft.com/virtualization/windowscontainers/images-eula). Confirm rights for the 39 DevExpress 21.1.5.0 runtime assemblies before transferring the archive.

Run in PowerShell from the private package directory. Stop on any failure. Preserve the prior image and configuration before loading. If this tag already points to another image, back it up under a distinct tag.

    $tag = 'rxwebreport:0.1.0-rc1-b358090'
    $tar = '.\rxwebreport-0.1.0-rc1.tar'
    if ((docker info --format '{{.OSType}}') -ne 'windows') { throw 'Windows engine required' }
    if ((Get-FileHash $tar -Algorithm SHA256).Hash -ne 'F8D93A825BC823DD2528746067A94126A8C25287C28BB9EFB88E614D24F1CF66') { throw 'Checksum mismatch' }
    docker load --input $tar
    if ($LASTEXITCODE -or (docker image inspect $tag --format '{{.Id}}') -ne 'sha256:d797240ae9c3939e5d12c7fcbe242f5efef6301fd43221d6211d3a029b7dd89c') { throw 'Import failed' }

## Configure and stage

Use the private Web.config.template from the handoff. Put a copy named Web.config in a dedicated access-controlled folder outside source control. Replace all six placeholders with approved XML-escaped MySQL connection strings. Never reuse any original embedded credentials. Give the report accounts only the required read rights. Confirm DB network ACLs, driver compatibility, TLS, date and timezone behavior. Ensure the app pool can read the copied file. Do not mount the whole package folder. Keep the runtime file, container writable layer and logs private. Do not use docker commit.

The app runs at the site root on port 80 with the 64-bit integrated IIS pool and .NET Framework 4.8.1. The test used a read-only configuration mount, no published ports, no external network and a disposable loopback database. No persistent storage was required for these requests. Verify temp writes and restart behavior on the target. Sessions are in process. Set up the approved TLS and authentication boundary before adding any route. The fixture accepted anonymous requests. Do not infer authorization from OWIN registration. Restrict the proxy to approved routes and validate query inputs. Preserve the query and extensionless 301 redirect.

    $runtime = 'C:\rxwebreport-runtime'
    if (!(Test-Path "$runtime\Web.config") -or (Select-String -LiteralPath "$runtime\Web.config" -SimpleMatch '__REPLACE_')) { throw 'Complete the runtime configuration' }
    docker run -d --name rx-rc1 --isolation=hyperv --memory=3g --network=none --mount "type=bind,source=$runtime,target=C:\runtime,readonly" $tag
    if ($LASTEXITCODE) { throw 'Container start failed' }
    docker inspect --format '{{.State.Health.Status}}' rx-rc1
    docker logs --tail 20 rx-rc1

This first isolated check tests startup only. Wait for healthy. Health checks cover IIS and TCP, not database access. For a connected staging test, use a separate named instance on an approved private network with restricted routing to a nonproduction database and test proxy. Replace --network=none with the approved network and use the host's approved private routing method. Do not publish an unrestricted host port. Require authenticated success and unauthorized denial before traffic cutover.

## Acceptance and rollback

Exercise the three paths listed in README.md. Verify the expected values, charts, accents, filenames and page counts against approved legacy IIS data. The private test evidence includes server-side paired output. No approved tray-client installation or legacy baseline was available. Verify the client save path and filename separately. Arial was absent from Server Core. Lucida Console changed wrapping and chart spacing. For exact typography, provision licensed [Windows font packages](https://learn.microsoft.com/en-us/virtualization/windowscontainers/deploy-containers/font-packages) in a revised build and repeat acceptance.

For an authorized cutover keep the prior IIS site and configuration available. Drain sessions before routing traffic. On regression restore the previous proxy route, verify all three downloads and preserve private logs. Stop only the new instance. For the isolated check above, run docker stop rx-rc1 followed by docker rm rx-rc1 after evidence collection. Never prune unrelated containers or volumes.
