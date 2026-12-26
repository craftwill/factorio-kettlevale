"""Build and verify the Factorio ZIP from the complete playable mod."""
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'mod' / 'kettlevale'
DIST = ROOT / 'dist'


def package():
    info = json.loads((MOD / 'info.json').read_bytes())
    if info['name'] != MOD.name or not all(x.isdecimal() for x in info['version'].split('.')) or info['version'].count('.') != 2:
        raise ValueError('Check the folder name and version against info.json')
    name = f"{MOD.name}_{info['version']}"
    files = {}
    for path in sorted(MOD.rglob('*')):
        rel = path.relative_to(MOD)
        if any(part.startswith('.') for part in rel.parts) or path.is_dir():
            continue
        if not path.resolve().is_relative_to(MOD) or (
            path.name != 'LICENSE' and path.suffix not in {'.cfg', '.jpg', '.json', '.lua', '.ogg', '.png', '.txt'}
        ):
            raise ValueError(f'Unexpected mod file: {rel}')
        files[f'{name}/{rel.as_posix()}'] = path
    DIST.mkdir(exist_ok=True)
    archive = DIST / f'{name}.zip'
    with NamedTemporaryFile(dir=DIST, suffix='.tmp', delete=False) as temp:
        staged = Path(temp.name)
    try:
        with ZipFile(staged, 'w') as out:
            for member, path in files.items():
                entry = ZipInfo(member)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                entry.compress_type = ZIP_STORED if path.suffix in {'.png', '.jpg', '.ogg'} else ZIP_DEFLATED
                out.writestr(entry, path.read_bytes())
        with ZipFile(staged) as packed:
            if packed.namelist() != list(files):
                raise ValueError('ZIP member list differs from mod folder')
            for member, path in files.items():
                if packed.read(member) != path.read_bytes():
                    raise ValueError(f'ZIP member mismatch: {member}')
        staged.replace(archive)
    finally:
        staged.unlink(missing_ok=True)
    with archive.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    print(f'{archive.name} · {len(files)} files verified · SHA-256 {digest}')


if __name__ == '__main__':
    package()
