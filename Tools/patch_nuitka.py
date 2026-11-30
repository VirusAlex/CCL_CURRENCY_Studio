"""Preserve PROGRAM_DIR in Nuitka 4.3.4's onefile path, in a venv only."""
import importlib.metadata,json,sys
from pathlib import Path
def patch():
 if sys.prefix==sys.base_prefix:raise RuntimeError('Use a virtual environment; system Nuitka is never modified.')
 if importlib.metadata.version('Nuitka')!='4.3.4':raise RuntimeError('The reviewed path patch targets Nuitka 4.3.4 only.')
 import nuitka
 options=Path(nuitka.__file__).parent/'options/Options.py';raw=options.read_text(encoding='utf-8')
 old='''    if options.onefile_tempdir_spec.startswith("{PROGRAM_DIR}"):
        options.onefile_tempdir_spec = options.onefile_tempdir_spec[
            len("{PROGRAM_DIR}") :
        ].lstrip("/\\\\")
'''
 marker='    # CurrencyStudio: preserve PROGRAM_DIR for native run-time expansion.'
 if old in raw:
  backup=options.with_suffix('.CurrencyStudio-original.py')
  if not backup.exists():backup.write_text(raw,encoding='utf-8')
  options.write_text(raw.replace(old,marker+'\n',1),encoding='utf-8')
 elif marker not in raw:raise RuntimeError('Unexpected Nuitka source; inspect before changing it.')
 return str(options)
if __name__=='__main__':print(patch())
