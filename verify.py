# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Kaido-MSVC
"""Run focused source, GUI and portable EXE checks without changing packages."""
import argparse
import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pefile
from PyInstaller.archive.readers import CArchiveReader

ROOT = Path(__file__).resolve().parent
# SHA-256 of the native members of the verified official PyMuPDF 2.3 Windows x64 wheel.
NATIVE_HASHES = {
    'mupdfcpp64.dll': 'bfd9df715516e86d3a9858e8fee93d68bd2d0b09c7cc7db8a55eac76d3f33eb2',
    '_mupdf.pyd': 'fbf59f700bda76d224c50948c80b5552a2d2f986ec316dcd3d75c2bd4164d2b5',
    '_extra.pyd': 'c2bcbde60368836d9fc4f28237a6722bbef805f6674cb09f2076411a563d3030',
    '_features.pyd': '57eb7f7b855c2619c68cea9f3c1148ddc0570a236eaa01b89bb5f86cb6fb156a',
    '_tgif.pyd': '02142dfaf2259c53470cb434d9648e83255c32ada87c12bee1422a992f8c946c',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=ROOT / 'dist' / 'PDF-to-JPG.exe')
    parser.add_argument('--unit-test-log', type=Path, help='Reuse the unit test result from build.ps1')
    args = parser.parse_args()
    exe = args.exe.resolve()
    if not exe.is_file():
        raise SystemExit(f'Build {exe} first using build.ps1.')
    run = ROOT / 'work' / ('verify-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    run.mkdir(parents=True)
    report = {'passed': False, 'exe': str(exe)}
    def execute(command, name, env=None, cwd=ROOT):
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, timeout=120)
        (run / (name + '.log')).write_bytes(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError(f'{name} failed, see {run}')
    if args.unit_test_log:
        unit_log = args.unit_test_log.read_text(encoding='utf-8-sig')
        if '\nRan ' not in unit_log or not unit_log.rstrip().endswith('\nOK'):
            raise SystemExit(f'The build unit test log does not show a pass: {args.unit_test_log}')
        (run / 'unit-tests.log').write_text(unit_log, encoding='utf-8')
    else:
        execute([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], 'unit-tests')
    archive = CArchiveReader(str(exe))
    native = {}
    for member in archive.toc:
        name = Path(member)
        if name.name.lower() != 'mupdfcpp64.dll' and not (
            name.parts[0] == 'pymupdf' and name.suffix.lower() in ('.dll', '.pyd')
        ):
            continue
        digest = hashlib.sha256(archive.extract(member)).hexdigest()
        assert digest == NATIVE_HASHES.get(name.name), f'Unexpected PDF native binary: {member} {digest}'
        assert name.name not in native, f'Duplicate PDF native binary: {member}'
        native[name.name] = digest
    assert {'mupdfcpp64.dll', '_mupdf.pyd'} <= native.keys(), native
    execute([sys.executable, 'app.py', '--smoke-test', str(run / 'source')], 'source-gui')
    source = json.loads((run / 'source' / 'report.json').read_text(encoding='utf8'))
    assert source['passed'] and not source['frozen'], source
    portable = run / '可攜驗證 日本語'
    portable.mkdir()
    target = portable / exe.name
    shutil.copy2(exe, target)
    env = os.environ.copy()
    windows = ctypes.create_unicode_buffer(32768)
    assert ctypes.windll.kernel32.GetWindowsDirectoryW(windows, len(windows))
    env['SystemRoot'] = windows.value
    env['PATH'] = str(Path(windows.value) / 'System32') + os.pathsep + windows.value
    for key in ('PYTHONPATH', 'PYTHONHOME', 'TCL_LIBRARY', 'TK_LIBRARY'):
        env.pop(key, None)
    execute([str(target), '--smoke-test', str(run / 'frozen')], 'exe-gui', env, portable)
    frozen = json.loads((run / 'frozen' / 'report.json').read_text(encoding='utf8'))
    assert frozen['passed'] and frozen['frozen'], frozen
    for gui in (source, frozen):
        assert (gui['pymupdf'], gui['mupdf']) == ('2.3', '1.28.7'), gui
        assert gui['mupdf_dll_sha256'] == NATIVE_HASHES['mupdfcpp64.dll'], gui
    with pefile.PE(str(exe)) as pe:
        assert pe.FILE_HEADER.Machine == 0x8664, 'EXE is not Windows x64'
        ids = [entry.id for entry in pe.DIRECTORY_ENTRY_RESOURCE.entries]
        assert 3 in ids and 14 in ids and 16 in ids, 'EXE icon / version resources missing'
        version = pe.VS_FIXEDFILEINFO[0]
        assert (version.FileVersionMS, version.FileVersionLS) == (1 << 16, 2 << 16)  # 1.0.2.0
    report.update(passed=True, bytes=exe.stat().st_size,
                  sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
                  source_gui=source, frozen_gui=frozen, pymupdf_native_sha256=native,
                  exe_icon_and_version_resources=True, python_removed_from_child_path=True)
    (run / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print('PASS: unit tests, source and portable GUI, Windows x64 EXE resources and native PDF binaries.')
    print('Report:', run / 'verification.json')


if __name__ == '__main__':
    main()
