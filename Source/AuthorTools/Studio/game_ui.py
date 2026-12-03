"""Game settings, folder workflow, installation inventory and clean deployment UI."""
import json,threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import game_install,package_io
class GameStudioMixin:
 def setup_game_controls(self):
  self.game_cache=self._workspace();self.last_build=None;self._game_busy=False
  self.settings_file=self.game_cache/'Settings.json'
  try:settings=json.loads(self.settings_file.read_text())
  except (OSError,ValueError):settings={}
  self.game_path=tk.StringVar(value=settings.get('game_folder',''))
  self.auto_install=tk.BooleanVar(value=settings.get('auto_install',False));self.export_zip=tk.BooleanVar(value=settings.get('export_zip',False))
  ttk.Button(self.top_bar,text='Settings',command=self.game_settings).pack(side='right',padx=6)
  ttk.Button(self.paths_frame,text='Choose folder...',command=lambda:self.guarded(self.choose_base_folder)).grid(row=0,column=4,padx=8)
  self.game_tab=ttk.Frame(self.tabs,padding=22);self.tabs.add(self.game_tab,text='  Game installation  ')
  ttk.Label(self.game_tab,text='Game installation',style='Heading.TLabel').pack(anchor='w')
  self.game_summary=tk.StringVar();ttk.Label(self.game_tab,textvariable=self.game_summary,wraplength=760).pack(fill='x',pady=12)
  bar=ttk.Frame(self.game_tab);bar.pack(fill='x',pady=6);self.game_buttons=[]
  for label,command in(('Refresh',self.refresh_installed),('Open installed mod',self.open_installed),('Install folder...',self.install_folder),('Install ZIP...',self.install_archive),('Clean mod',self.clean_mod)):
   button=ttk.Button(bar,text=label,command=lambda c=command:self.guarded(c));button.pack(side='left',padx=(0,6));self.game_buttons.append(button)
  self.installed_tree=ttk.Treeview(self.game_tab,columns=('code','name','notes','stories'),show='headings',height=8)
  for name,title,width in(('code','Currency',85),('name','Name',210),('notes','Denominations',280),('stories','Story quests',100)):
   self.installed_tree.heading(name,text=title);self.installed_tree.column(name,width=width,stretch=True)
  self.installed_tree.pack(fill='both',expand=True,pady=10)
  ttk.Label(self.game_tab,text='Deployment replaces Currency Framework as a complete set, including obsolete native containers.\nClean mod removes only this framework from the game. Backups are kept beside the editor.\nOther mods, game saves, projects and image sets are preserved.',style='Muted.TLabel',wraplength=770).pack(anchor='w')
  options=ttk.Frame(self.build_content);options.grid(row=5,column=0,columnspan=2,sticky='w',pady=6)
  ttk.Checkbutton(options,text='Export ZIP with build',variable=self.export_zip,command=self.save_game_settings).pack(side='left')
  ttk.Checkbutton(options,text='Install automatically after build',variable=self.auto_install,command=self.save_game_settings).pack(side='left',padx=16)
  actions=ttk.Frame(self.build_content);actions.grid(row=6,column=0,columnspan=2,sticky='w')
  for label,command in(('Install latest build',self.install_latest),('Export latest folder as ZIP...',self.export_latest)):
   b=ttk.Button(actions,text=label,command=lambda c=command:self.guarded(c));b.pack(side='left',padx=(0,8));self.game_buttons.append(b)
  self.refresh_installed()
 def save_game_settings(self):
  self.game_cache.mkdir(parents=True,exist_ok=True)
  target=self.settings_file;pending=target.with_suffix('.pending')
  pending.write_text(json.dumps({'game_folder':self.game_path.get(),'auto_install':self.auto_install.get(),'export_zip':self.export_zip.get()},indent=2));pending.replace(target)
 def game_settings(self):
  dialog=tk.Toplevel(self);dialog.title('Settings');dialog.transient(self);dialog.grab_set();dialog.columnconfigure(1,weight=1)
  path=tk.StringVar(value=self.game_path.get())
  ttk.Label(dialog,text='Cash Cleaner Simulator folder').grid(row=0,column=0,columnspan=3,sticky='w',padx=18,pady=12)
  ttk.Entry(dialog,textvariable=path,width=76).grid(row=1,column=0,columnspan=2,sticky='ew',padx=18)
  def browse():
   chosen=filedialog.askdirectory(parent=dialog,title='Choose the game folder',initialdir=path.get()or None)
   if chosen:path.set(chosen)
  ttk.Button(dialog,text='Browse...',command=browse).grid(row=1,column=2,padx=12)
  ttk.Label(dialog,text='Select the folder containing Binaries and Content. Settings and backups stay beside this editor.',wraplength=680).grid(row=2,column=0,columnspan=3,padx=18,pady=14)
  def save():
   try:
    folder=game_install.game_folder(path.get());self.game_path.set(str(folder));self.save_game_settings();self.refresh_installed();dialog.destroy()
   except Exception as e:messagebox.showerror('Settings',str(e),parent=dialog)
  ttk.Button(dialog,text='Save',command=save).grid(row=3,column=2,padx=12,pady=12)
 def require_game(self):
  if not self.game_path.get():raise ValueError('Choose the game folder in Settings first.')
  return game_install.game_folder(self.game_path.get())
 def refresh_installed(self):
  self.installed_tree.delete(*self.installed_tree.get_children())
  if not self.game_path.get():self.game_summary.set('Choose your game folder in Settings.');return
  try:
   result=game_install.inspect(self.game_path.get())
   for row in result['currencies']:
    story=row['story_quests'];self.installed_tree.insert('','end',values=(row['code'],row['name'],', '.join(map(str,row['denominations'])),story.get('count',0)if story.get('enabled')else 0))
   self.game_summary.set(result['game']+'\n'+(result['version']+' | '+str(len(result['currencies']))+' currencies | '+str(len(result['files']))+' files'if result['installed']else'Currency Framework is not installed.')+('\n'+'\n'.join(result['warnings'])if result['warnings']else''))
  except Exception as e:self.game_summary.set(str(e))
 def choose_base_folder(self):
  folder=filedialog.askdirectory(title='Open a mod package folder or installed game folder')
  if folder:self.open_mod_folder(folder)
 def open_mod_folder(self,folder):
  folder=package_io.root_folder(folder)
  # A working copy preserves the open project when deployment changes the game
  # or Clean mod removes its installed source. Ordinary project folders stay live.
  if(folder/'Binaries/Win64/CashCleanerSim-Win64-Shipping.exe').is_file():folder=package_io.save_base(folder,self.game_cache/'WorkingFolders')
  self.base_path.set(str(folder));self.load_base();self.tabs.select(self.composition_tab)
 def open_installed(self):
  self.open_mod_folder(self.require_game())
 def set_game_busy(self,busy):
  self._game_busy=busy;self.build_button.state(['disabled'if busy else'!disabled'])
  for b in self.game_buttons:b.state(['disabled'if busy else'!disabled'])
 def _game_operation(self,source=None,clean=False):
  if self._game_busy:raise ValueError('Wait for the current build or installation to finish.')
  game=self.require_game();self.set_game_busy(True);self.progress.start(12)
  def worker():
   try:
    progress=lambda s:self.events.put(('progress',s))
    result=game_install.clean(game,self.game_cache,progress)if clean else game_install.deploy(game,source,self.game_cache,progress)
    self.events.put(('game-done',result))
   except Exception as e:self.events.put(('error',str(e)))
  threading.Thread(target=worker,daemon=True).start()
 def install_latest(self):
  if not self.last_build:raise ValueError('Build a package folder first.')
  self._game_operation(self.last_build['folder'])
 def install_folder(self):
  folder=filedialog.askdirectory(title='Choose a complete mod package folder')
  if folder:self._game_operation(folder)
 def install_archive(self):
  path=filedialog.askopenfilename(title='Install a complete mod ZIP',filetypes=[('Mod ZIP','*.zip')])
  if path:self._game_operation(path)
 def clean_mod(self):
  self.require_game()
  if messagebox.askyesno('Clean Currency Framework','Remove Currency Framework and all of its native containers from this game?\n\nA backup will be kept. Saves and other mods will be preserved.',parent=self):self._game_operation(clean=True)
 def export_latest(self):
  if not self.last_build:raise ValueError('Build a package folder first.')
  path=filedialog.asksaveasfilename(title='Export mod ZIP',initialfile=Path(self.last_build['folder']).name+'.zip',defaultextension='.zip',filetypes=[('Mod ZIP','*.zip')])
  if path:package_io.export_zip(self.last_build['folder'],path);self.status.set('ZIP exported: '+path)
 def finished_build(self,result):
  self.last_build=result;self.log.insert('end','\nFolder: '+result['folder']+'\n'+('ZIP: '+result['zip']+'\n'if result.get('zip')else''))
  if result.get('install_error'):self.status.set('Folder built; installation failed: '+result['install_error']);messagebox.showwarning('Installation failed',result['install_error'],parent=self)
  else:self.status.set('Built and installed successfully.'if result.get('installation')else'Package folder ready.');self.refresh_installed()
 def finished_game(self,result):
  self.refresh_installed();self.status.set(('Installed.'if result['operation']=='install'else'Mod removed.')+' Backup: '+result['backup']);self.log.insert('end','\nBackup: '+result['backup']+'\n')
