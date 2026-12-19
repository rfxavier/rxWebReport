"""Generate a review candidate, never an automatic redistribution approval."""
import argparse
import csv
import hashlib
from pathlib import Path, PureWindowsPath
import re


def rows(publish, app):
    publish = publish.resolve(strict=True)
    paths = [
        publish / name for name in (
            'Global.asax', 'Content/Images/LogoAux.png',
            'frmAgyliti/Bacio/relDadosSensor.aspx',
            'frmAgyliti/DadosSensor/relDadosSensor.aspx',
            'frmAgyliti/JaSaude/DownloadSalasTempHR.aspx',
        )
    ]
    paths.extend(sorted((publish / 'bin').glob('*.dll')))
    paths.extend(sorted((publish / 'bin/roslyn').glob('*.*')))
    bundles = (app / 'App_Start/BundleConfig.cs').read_text(encoding='utf-8-sig')
    paths.extend(publish / name for name in re.findall(
        r'"~/(Scripts/WebForms/[A-Za-z0-9./_-]+\.js)"', bundles
    ))
    if len(paths) != 257:
        raise ValueError('Published file count changed. Review dependencies first.')
    seen = set()
    for path in paths:
        name = str(PureWindowsPath(path.relative_to(publish)))
        if (path.resolve(strict=True) != path or not path.is_file()
                or '..' in path.parts or name.lower() in seen
                or path.suffix.lower() not in {
                    '.asax', '.png', '.aspx', '.dll', '.js',
                    '.exe', '.config', '.rsp', '.targets'
                }):
            raise ValueError(name)
        seen.add(name.lower())
        yield name, hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('publish', 'app', 'csv'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    entries = list(rows(args.publish, args.app))
    with args.csv.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('Path', 'SHA256'))
        writer.writerows(entries)
