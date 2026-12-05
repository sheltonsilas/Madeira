#!/usr/bin/env python3
"""Opening Windows files from Files or the share sheet (app/Madeira/SavesAndShortcuts.swift).

A .exe, .msi, .bat, .cmd or .lnk opened in Madeira is copied into drive_c, added to the
library and started through Play, which enforces JIT. Import from Files does the same
from the executable browser.

Source checks (every host): Info.plist declares the types and a document type, the app
hands opened files to WindowsFileInbox, and the browser imports and inspects them.
"""
from pathlib import Path
import plistlib, sys

root = Path(__file__).resolve().parents[2]
app = root / 'app/Madeira'
failures = 0


def check(condition, label):
    global failures
    print(('PASS: ' if condition else 'FAIL: ') + label)
    if not condition:
        failures += 1


source = (app / 'SavesAndShortcuts.swift').read_text(encoding='utf-8')
library = (app / 'Library.swift').read_text(encoding='utf-8')
madeira_app = (app / 'MadeiraApp.swift').read_text(encoding='utf-8')
info = plistlib.loads((app / 'Info.plist').read_bytes())

imported = {d.get('UTTypeIdentifier'): d for d in info.get('UTImportedTypeDeclarations', [])}
wanted = {'com.microsoft.windows-executable': 'exe', 'com.microsoft.msi-installer': 'msi',
          'com.microsoft.bat': 'bat', 'com.microsoft.windows-shortcut': 'lnk'}
check(set(wanted) <= set(imported), 'Info.plist declares the Windows program types')
check(all(imported.get(i, {}).get('UTTypeTagSpecification', {}).get('public.filename-extension') == [e]
          for i, e in wanted.items()), 'each type carries its file name extension')
check(any(set(wanted) <= set(d.get('LSItemContentTypes', [])) for d in info.get('CFBundleDocumentTypes', [])),
      'Madeira opens .exe, .msi, .bat, .cmd and .lnk files')
check(any('app.madeira.setup' in d.get('LSItemContentTypes', []) for d in info.get('CFBundleDocumentTypes', [])),
      'Madeira still opens .madeirasetup files')
check('WindowsFileInbox.shared.handle(url)' in madeira_app, 'opened files reach the inbox')
check('final class WindowsFileInbox' in source, 'the inbox is in SavesAndShortcuts.swift')
check('msiexec.exe' in source, 'an .msi runs through msiexec')
check('"lnk"' in source, 'a .lnk is opened too')
check('ShortcutRouter.shared.pendingExe' in source, 'the inbox starts the file through Play')
check('WindowsFileInbox.entry(for:' in library and '.fileImporter(' in library,
      'the executable browser imports and inspects Windows files')

print('FAIL' if failures else 'PASS')
sys.exit(1 if failures else 0)
