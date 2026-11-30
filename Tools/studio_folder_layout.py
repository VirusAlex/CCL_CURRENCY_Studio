"""Shared transparent launcher build and two-folder standalone layout."""
import hashlib,os,shutil,struct,subprocess
from pathlib import Path

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def overlay_bytes(path):
 raw=Path(path).read_bytes();pe=struct.unpack_from('<I',raw,0x3c)[0]
 assert raw[:2]==b'MZ'and raw[pe:pe+4]==b'PE\0\0'
 count=struct.unpack_from('<H',raw,pe+6)[0];sections=pe+24+struct.unpack_from('<H',raw,pe+20)[0]
 return len(raw)-max(sum(struct.unpack_from('<II',raw,sections+i*40+16))for i in range(count))
def build_launcher(root,work):
 root=Path(root).resolve();work=Path(work).resolve();work.mkdir(parents=True,exist_ok=True)
 source=root/'Source/Launcher/CurrencyStudioLauncher.c';shutil.copy2(source,work/source.name)
 vswhere=Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio/Installer/vswhere.exe'
 result=subprocess.run([str(vswhere),'-latest','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-property','installationPath'],capture_output=True,text=True,check=True)
 vcvars=Path(result.stdout.strip())/'VC/Auxiliary/Build/vcvars64.bat';assert vcvars.is_file()
 script=work/'build-launcher.cmd';script.write_text('@echo off\ncall "'+str(vcvars)+'"\nif errorlevel 1 exit /b 1\ncl /nologo /O2 /W4 /MT /DUNICODE /D_UNICODE CurrencyStudioLauncher.c /Fe:CurrencyStudio.exe /link /SUBSYSTEM:WINDOWS user32.lib\nexit /b %errorlevel%\n')
 result=subprocess.run(['cmd.exe','/d','/c',str(script)],cwd=work,capture_output=True)
 (work/'compiler.log').write_bytes(result.stdout+result.stderr);assert result.returncode==0,'Launcher compiler failed: '+str(work/'compiler.log')
 exe=work/'CurrencyStudio.exe';assert overlay_bytes(exe)==0;return exe
def assemble(dist,target,launcher,documents):
 dist=Path(dist).resolve();target=Path(target).resolve();assert not target.exists(),'Preserve the previous layout before replacing it'
 app=target/'CashStudioData/App';shutil.copytree(dist,app,ignore=shutil.ignore_patterns('CurrencyStudio.exe','CacheStudioFiles','CashStudioData'))
 shutil.copy2(dist/'CurrencyStudio.exe',app/'CurrencyStudioApp.exe')
 shutil.copy2(launcher,target/'CurrencyStudio.exe');docs=target/'Documents';docs.mkdir()
 for name,path in documents.items():shutil.copy2(path,docs/name)
 assert {p.name for p in target.iterdir()}=={'CurrencyStudio.exe','CashStudioData','Documents'}
 assert not list(target.rglob('*.zip'))
 return target/'CurrencyStudio.exe'
