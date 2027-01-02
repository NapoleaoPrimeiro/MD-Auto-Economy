"""Package a generated 1.5 build for the HOI4 mod directory, without source or caches."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def package(build, output):
    mod = 'MD_Auto_Economy'
    descriptor = (build / mod / 'descriptor.mod').read_text()
    if 'version="1.5"' not in descriptor or (build / (mod+'.mod')).read_text() != descriptor + f'path="mod/{mod}"\n':
        raise ValueError('Mismatched 1.5 descriptors')
    contents = {p.relative_to(build).as_posix():p.read_bytes()
                for p in sorted(build.rglob('*')) if p.is_file()}
    for name in ('README.txt', mod+'.mod',mod+'/common/scripted_effects/MDAE_effects.txt',
                 mod+'/events/MDAE_events.txt',mod+'/SAVE_LOGS.bat',mod+'/save_logs.ps1'):
        if not contents.get(name):
            raise ValueError('Missing '+name)
    for name in contents:
        if name not in {'README.txt',mod+'.mod'} and not name.startswith(mod+'/'):
            raise ValueError('Unexpected file in build: '+name)
        if name.endswith('.yml') and not contents[name].startswith(b'\xef\xbb\xbf'):
            raise ValueError('Missing UTF-8 BOM in '+name)
    if len(contents)!=33 or b'\xc2\xa7NNAT' in contents['README.txt']:
        raise ValueError('Check the file manifest and README')
    temp = output.with_suffix('.zip.tmp')
    with ZipFile(temp,'w') as z:
        for name, data in contents.items():
            info = ZipInfo(name, (2027,1,2,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(temp) as z:
        if z.testzip() or z.namelist()!=list(contents) or not all(z.read(n)==d for n,d in contents.items()):
            raise ValueError('ZIP verification failed')
    temp.replace(output)
    print(output, len(contents), 'files, SHA-256', hashlib.sha256(output.read_bytes()).hexdigest())


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('build',type=Path)
    cli.add_argument('output',type=Path)
    opts=cli.parse_args()
    package(opts.build,opts.output)
