"""Version-pinned venv-only runtime path patch; no packing or process wrapper."""
import hashlib,importlib.metadata,shutil,sys
from pathlib import Path
def patch(history):
 if sys.prefix==sys.base_prefix:raise RuntimeError('Use a virtual environment; system Nuitka is not modified.')
 assert importlib.metadata.version('Nuitka')=='4.3.4'
 import nuitka
 file=Path(nuitka.__file__).parent/'build/static_src/CompiledCodeHelpers.c'
 raw=file.read_text(encoding='utf-8');marker='/* CashStudio: explicit project-only standalone resource directory. */'
 if marker in raw:
  raw=raw.replace('appendStringSafeW(studio_directory, L"','appendStringSafeW(studio_directory, "')
  file.write_text(raw,encoding='utf-8')
 if marker not in raw:
  before='''        stripFilenameW(binary_directory);
        makeShortFilename(binary_directory, sizeof(binary_directory) / sizeof(wchar_t));'''
  after='''        stripFilenameW(binary_directory);
        /* CashStudio: explicit project-only standalone resource directory. */
#if defined(CASH_STUDIO_DATA_LAYOUT)
        wchar_t studio_directory[MAXPATHLEN + 1];
        copyStringSafeW(studio_directory, binary_directory, MAXPATHLEN + 1);
        appendStringSafeW(studio_directory, "\\\\CashStudioData\\\\App", MAXPATHLEN + 1);
        DWORD studio_attributes = GetFileAttributesW(studio_directory);
        if (studio_attributes != INVALID_FILE_ATTRIBUTES && (studio_attributes & FILE_ATTRIBUTE_DIRECTORY)) {
            copyStringSafeW(binary_directory, studio_directory, MAXPATHLEN + 1);
        }
#endif
        makeShortFilename(binary_directory, sizeof(binary_directory) / sizeof(wchar_t));'''
  assert raw.count(before)==1,'Unexpected Nuitka runtime; inspect before patching'
  history=Path(history);history.mkdir(parents=True,exist_ok=True);shutil.copy2(file,history/'CompiledCodeHelpers-before-layout.c')
  file.write_text(raw.replace(before,after,1),encoding='utf-8')
 dll_file=Path(nuitka.__file__).parent/'build/static_src/HelpersFilesystemPaths.c'
 dll_raw=dll_file.read_text(encoding='utf-8');dll_marker='/* CashStudio: project-only extension module directory. */'
 if dll_marker in dll_raw:
  dll_raw=dll_raw.replace('appendStringSafeW(studio_directory, L"','appendStringSafeW(studio_directory, "')
  dll_file.write_text(dll_raw,encoding='utf-8')
 if dll_marker not in dll_raw:
  before='''        copyStringSafeFilename(path, getDllFilename(), MAXPATHLEN);
        stripFilenameW(path);'''
  after='''        copyStringSafeFilename(path, getDllFilename(), MAXPATHLEN);
        stripFilenameW(path);
        /* CashStudio: project-only extension module directory. */
#if defined(CASH_STUDIO_DATA_LAYOUT)
        wchar_t studio_directory[MAXPATHLEN + 1];
        copyStringSafeW(studio_directory, path, MAXPATHLEN + 1);
        appendStringSafeW(studio_directory, "\\\\CashStudioData\\\\App", MAXPATHLEN + 1);
        DWORD studio_attributes = GetFileAttributesW(studio_directory);
        if (studio_attributes != INVALID_FILE_ATTRIBUTES && (studio_attributes & FILE_ATTRIBUTE_DIRECTORY)) {
            copyStringSafeW(path, studio_directory, MAXPATHLEN + 1);
        }
#endif'''
  assert dll_raw.count(before)==1,'Unexpected Nuitka DLL runtime; inspect before patching'
  history=Path(history);history.mkdir(parents=True,exist_ok=True);shutil.copy2(dll_file,history/'HelpersFilesystemPaths-before-layout.c')
  dll_file.write_text(dll_raw.replace(before,after,1),encoding='utf-8')
 return {'purpose':'Project-only standalone resource path; EXE identity remains unchanged','files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in(file,dll_file)}}
if __name__=='__main__':
 import json
 print(json.dumps(patch(Path(sys.argv[1])),indent=2))
