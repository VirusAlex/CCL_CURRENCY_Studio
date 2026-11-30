"""Windows desktop currency editor. Run with Python 3.10+ and Pillow."""
import copy,json,os,queue,shutil,sys,threading,tempfile,hashlib,io,zipfile
from pathlib import Path
sys.dont_write_bytecode=True
PORTABLE_CACHE=Path(__compiled__.containing_dir).resolve()/'CacheStudioFiles'if'__compiled__'in globals()else None
if PORTABLE_CACHE is not None:
    portable_temp=PORTABLE_CACHE/'Temp';portable_temp.mkdir(parents=True,exist_ok=True)
    os.environ['TEMP']=str(portable_temp);os.environ['TMP']=str(portable_temp);tempfile.tempdir=str(portable_temp)
import tkinter as tk
from tkinter import ttk,filedialog,messagebox,colorchooser
from PIL import Image,ImageTk,ImageOps
from builder import base_info,validate_project,composition_summary,pile_capacity,selected_base,selected_new,build,sha,MOD,FRONT,BACK
from studio_version import VERSION,CREATOR
import story_data,zip_import
import package_io,game_install
from game_ui import GameStudioMixin
from native_ui import NativeCurrencyMixin

HERE=Path(__file__).resolve().parent
def workspace():
    if PORTABLE_CACHE is not None:return PORTABLE_CACHE
    for parent in HERE.parents:
        if(parent/'Source/Scripts/CFQuests.lua').exists():return parent
    return HERE

class Studio(NativeCurrencyMixin,GameStudioMixin,tk.Tk):
    def __init__(self):
        if '__compiled__'not in globals()and 'WindowsApps'in sys.base_prefix:
            # Tcl's native loader cannot read scripts from some packaged Python
            # locations. Set a readable matching copy BEFORE Tcl initializes.
            source=Path(sys.base_prefix)/'tcl'
            cache=workspace()/'StudioRuntimeCache'/hashlib.sha256(str(source).encode()).hexdigest()[:12]
            if not(cache/'tcl8.6/init.tcl').is_file():shutil.copytree(source,cache,dirs_exist_ok=True)
            os.environ['TCL_LIBRARY']=str(cache/'tcl8.6');os.environ['TK_LIBRARY']=str(cache/'tk8.6')
        super().__init__()
        self.title('Currency Studio · Cash Cleaner Simulator');self.geometry('1280x900');self.minsize(1120,790)
        self.configure(bg='#eef3f5');self.currencies=[];self.current=None;self.note_index=None;self.base=None;self.base_selection={};self.story_choices={};self.story_widgets={};self.loaded_base_path=None;self.events=queue.Queue();self.photos=[];self.composition_photos=[];self.composition_rows={}
        self.vars={k:tk.StringVar()for k in('id','code','name','symbol','icon_image','usd_rate','value','front','back','uv_front','uv_back','atlas','uv_atlas','tape_donor','tape_color','credits')}
        self.base_edits={};self.editing_base=None;self.identity_entries={}
        self.no_uv=tk.BooleanVar(value=True);self.base_path=tk.StringVar();self.output=tk.StringVar(value=str(workspace()/'StudioBuilds'));self.release=tk.StringVar(value='CurrencyFramework-Custom');self.status=tk.StringVar(value="Choose your ZIP contents. Use the button on the left to add currencies.");self.counts=tk.StringVar(value='')
        self.base_display=tk.StringVar();self.base_path.trace_add('write',self.update_base_display)
        style=ttk.Style(self);style.theme_use('clam')
        style.configure('.',font=('Segoe UI',10),background='#eef3f5',foreground='#182e3b')
        style.configure('TFrame',background='#eef3f5');style.configure('Card.TFrame',background='white')
        style.configure('Card.TLabel',background='white');style.configure('Title.TLabel',font=('Segoe UI Semibold',26))
        style.configure('Heading.TLabel',font=('Segoe UI Semibold',15));style.configure('Muted.TLabel',foreground='#637b87')
        style.configure('TButton',padding=(12,8));style.configure('Accent.TButton',background='#087f8c',foreground='white',font=('Segoe UI Semibold',10))
        style.map('Accent.TButton',background=[('active','#056b77'),('disabled','#94abb1')])
        style.configure('Treeview',rowheight=32,background='white',fieldbackground='white',borderwidth=0)
        style.configure('Treeview.Heading',font=('Segoe UI Semibold',10),padding=8)
        self._layout();self.setup_game_controls();self.setup_native_controls();self.after(100,self._events)
        self.editing_enabled(False)
        core=HERE/'Template/CurrencyFramework-Core.zip'
        if not core.is_file()and'__compiled__'not in globals():core=workspace()/'Build/Package/CurrencyFrameworkTools/Studio/Template/CurrencyFramework-Core.zip'
        if core.is_file():
            self.base_path.set(str(core))
            try:self.load_base(silent=True)
            except Exception:self.base_path.set('')
        # Show the completed editor even when a console-less parent supplied
        # a hidden initial startup state; avoid displaying half-built widgets.
        self.update_idletasks();self.withdraw();self.after(100,self.deiconify)

    def _workspace(self):return workspace()

    def _layout(self):
        top=ttk.Frame(self,padding=(24,18));top.pack(fill='x');self.top_bar=top
        ttk.Label(top,text='Currency Studio',style='Title.TLabel').pack(side='left')
        ttk.Label(top,text="Custom currencies for Cash Cleaner Simulator",style='Muted.TLabel').pack(side='left',padx=22)
        ttk.Button(top,text='About',command=self.about).pack(side='right',padx=(8,0))
        ttk.Button(top,text="Open project",command=self.open_project).pack(side='right')
        ttk.Button(top,text="Save project",command=self.save_project).pack(side='right',padx=8)
        ttk.Button(top,text='New package',command=lambda:self.guarded(self.new_package)).pack(side='right',padx=8)
        paths=ttk.Frame(self,padding=(24,0,24,14));paths.pack(fill='x');paths.columnconfigure(1,weight=1);self.paths_frame=paths
        ttk.Label(paths,text="Base mod").grid(row=0,column=0,sticky='w',padx=(0,12))
        self.base_entry=ttk.Entry(paths,textvariable=self.base_display,state='readonly');self.base_entry.grid(row=0,column=1,sticky='ew');ttk.Button(paths,text="Choose ZIP…",command=self.choose_base).grid(row=0,column=2,padx=(10,0))
        self.import_zips_button=ttk.Button(paths,text='Import ZIPs…',command=lambda:self.guarded(self.import_zips));self.import_zips_button.grid(row=0,column=3,padx=(8,0))
        ttk.Label(paths,textvariable=self.counts,style='Muted.TLabel').grid(row=1,column=1,sticky='w',pady=(5,0))
        body=ttk.Panedwindow(self,orient='horizontal');body.pack(fill='both',expand=True,padx=24)
        sidebar=ttk.Frame(body,padding=14,style='Card.TFrame');body.add(sidebar,weight=1);self.currency_sidebar=sidebar
        ttk.Label(sidebar,text="New currencies",style='Card.TLabel',font=('Segoe UI Semibold',13)).pack(anchor='w',pady=(0,10))
        self.list=tk.Listbox(sidebar,font=('Segoe UI',12),width=23,borderwidth=0,highlightthickness=0,bg='white',selectbackground='#d9eff0',selectforeground='#124b53',activestyle='none',exportselection=False)
        self.list.pack(fill='both',expand=True);self.list.bind('<<ListboxSelect>>',self.select_currency)
        ttk.Button(sidebar,text="+ Add currency",command=self.add_currency,style='Accent.TButton').pack(fill='x',pady=(12,6))
        ttk.Button(sidebar,text="Remove from project",command=self.remove_currency).pack(fill='x')
        self.tabs=ttk.Notebook(body);body.add(self.tabs,weight=5)
        self.composition_tab=ttk.Frame(self.tabs,padding=18);self.currency_tab=ttk.Frame(self.tabs,padding=24);self.notes_tab=ttk.Frame(self.tabs,padding=18);self.quests_tab=ttk.Frame(self.tabs,padding=18);self.build_tab=ttk.Frame(self.tabs,padding=24)
        for frame,title in((self.composition_tab,"  Package contents  "),(self.currency_tab,"  Currency  "),(self.notes_tab,"  Banknotes & ribbons  "),(self.quests_tab,'  Quests  '),(self.build_tab,"  Build folder  ")):self.tabs.add(frame,text=title)
        self.currency_tab.columnconfigure(1,weight=1)
        ttk.Label(self.currency_tab,text="Currency details",style='Heading.TLabel').grid(row=0,column=0,columnspan=2,sticky='w',pady=(0,18))
        fields=[('id',"Pack ID","For example, PLN2026. Keep this ID stable after installation."),('code',"Currency code","For example, PLN; registered as a separate game currency."),('name',"Name","Full name of this banknote set."),('symbol',"Symbol","In-game label, such as PLN, zł or ₴."),('usd_rate',"USD per unit","Game balance: enter 1 for parity with USD. Bundled UAH uses 1 UAH = 1 USD.")]
        for row,(key,title,hint)in enumerate(fields,1):
            ttk.Label(self.currency_tab,text=title).grid(row=row*2-1,column=0,sticky='w',padx=(0,18),pady=(9,0))
            entry=ttk.Entry(self.currency_tab,textvariable=self.vars[key]);entry.grid(row=row*2-1,column=1,sticky='ew',pady=(9,0));self.identity_entries[key]=entry
            ttk.Label(self.currency_tab,text=hint,style='Muted.TLabel',wraplength=650).grid(row=row*2,column=1,sticky='w',pady=(4,8))
        ttk.Label(self.currency_tab,text="Sources / license").grid(row=11,column=0,sticky='w',pady=12)
        ttk.Entry(self.currency_tab,textvariable=self.vars['credits']).grid(row=11,column=1,sticky='ew')
        ttk.Label(self.currency_tab,text='T3 screen icon').grid(row=12,column=0,sticky='w',pady=(10,0))
        icon_row=ttk.Frame(self.currency_tab);icon_row.grid(row=12,column=1,sticky='ew',pady=(10,0));icon_row.columnconfigure(0,weight=1)
        ttk.Entry(icon_row,textvariable=self.vars['icon_image'],state='readonly').grid(row=0,column=0,sticky='ew')
        ttk.Button(icon_row,text='Choose PNG…',command=lambda:self.guarded(self.choose_icon)).grid(row=0,column=1,padx=6)
        ttk.Button(icon_row,text='Auto from symbol',command=lambda:self.vars['icon_image'].set('')).grid(row=0,column=2)
        ttk.Label(self.currency_tab,text='Square PNG · 1:1 · recommended 128 × 128 px · transparent background.\nLeave empty to generate from Symbol. Native screen size: 55 × 55.',style='Muted.TLabel',wraplength=650).grid(row=13,column=1,sticky='w',pady=4)
        self.icon_preview=ttk.Label(self.currency_tab,background='#243a50');self.icon_preview.grid(row=14,column=1,sticky='w',pady=4)
        for key in('symbol','icon_image'):self.vars[key].trace_add('write',self.preview_icon)
        ttk.Label(self.currency_tab,text="Currencies automatically join quests, T3, the scanner, packs and piles.",style='Muted.TLabel',wraplength=720).grid(row=15,column=0,columnspan=2,sticky='w',pady=12)
        self._notes_layout();self._build_layout();self._composition_layout();self._quests_layout()
        self.tabs.bind('<<NotebookTabChanged>>',self.tab_changed)
        bottom=ttk.Frame(self,padding=(24,14));bottom.pack(side='bottom',fill='x',before=body);ttk.Label(bottom,textvariable=self.status,wraplength=1120).pack(anchor='w')

    def _notes_layout(self):
        canvas=tk.Canvas(self.notes_tab,bg='#eef3f5',highlightthickness=0)
        scrollbar=ttk.Scrollbar(self.notes_tab,orient='vertical',command=canvas.yview);scrollbar.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True);canvas.configure(yscrollcommand=scrollbar.set)
        content=ttk.Frame(canvas);self.notes_content=content;window=canvas.create_window((0,0),window=content,anchor='nw')
        content.bind('<Configure>',lambda event:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda event:canvas.itemconfigure(window,width=event.width))
        def wheel(event):
            widget=self.winfo_containing(event.x_root,event.y_root)
            if widget is not None and str(widget).startswith(str(content)):
                canvas.yview_scroll(-int(event.delta/120),'units');return 'break'
        self.bind_all('<MouseWheel>',wheel,add='+')
        heading=ttk.Frame(content);heading.pack(fill='x')
        ttk.Label(heading,text="Denominations and artwork",style='Heading.TLabel').pack(side='left')
        ttk.Button(heading,text="+ Banknote",command=self.add_note).pack(side='right');ttk.Button(heading,text="Remove",command=self.remove_note).pack(side='right',padx=6)
        self.table=ttk.Treeview(content,columns=('value','images','ribbon'),show='headings',height=4,selectmode='browse')
        for key,title,width in(('value',"Denomination",110),('images',"Images",320),('ribbon',"Ribbon",200)):
            self.table.heading(key,text=title);self.table.column(key,width=width)
        self.table.pack(fill='x',pady=(12,14));self.table.bind('<<TreeviewSelect>>',self.select_note)
        editor=ttk.Frame(content);self.notes_editor=editor;editor.pack(fill='both',expand=True);editor.columnconfigure(1,weight=1)
        ttk.Label(editor,text="Denomination").grid(row=0,column=0,sticky='w',padx=(0,12));self.value_entry=ttk.Entry(editor,textvariable=self.vars['value'],width=15);self.value_entry.grid(row=0,column=1,sticky='w')
        for row,(key,title)in enumerate((('front',"Front side"),('back',"Back side"),('uv_front',"Front UV"),('uv_back',"Back UV")),1):
            ttk.Label(editor,text=title).grid(row=row,column=0,sticky='w',pady=5)
            ttk.Entry(editor,textvariable=self.vars[key]).grid(row=row,column=1,sticky='ew',pady=5)
            ttk.Button(editor,text="Browse…",command=lambda k=key:self.choose_image(k)).grid(row=row,column=2,padx=(8,0))
            ttk.Label(editor,text='1008 × 430 px\n2.34:1',style='Muted.TLabel').grid(row=row,column=3,padx=8,sticky='w')
        ttk.Checkbutton(editor,text="This banknote has no UV artwork",variable=self.no_uv).grid(row=5,column=1,sticky='w',pady=5)
        ttk.Label(editor,text="Pack ribbon").grid(row=6,column=0,sticky='w')
        self.donor=ttk.Combobox(editor,textvariable=self.vars['tape_donor'],values=("Auto",'GBP.5','USD.10','USD.20','USD.50','USD.100'),state='readonly',width=18);self.donor.grid(row=6,column=1,sticky='w',pady=5)
        color=ttk.Frame(editor);color.grid(row=7,column=1,sticky='w')
        ttk.Entry(color,textvariable=self.vars['tape_color'],width=12).pack(side='left');ttk.Button(color,text="Custom color…",command=self.choose_color).pack(side='left',padx=6)
        ttk.Button(color,text="Game color",command=lambda:self.vars['tape_color'].set('')).pack(side='left')
        ttk.Button(editor,text="Apply banknote",command=self.apply_note,style='Accent.TButton').grid(row=8,column=1,sticky='w',pady=10)
        previews=ttk.Frame(editor);previews.grid(row=9,column=0,columnspan=3,sticky='nsew',pady=6);previews.columnconfigure((0,1),weight=1)
        self.front_preview=tk.Label(previews,bg='#e0e9ed',text="Front side",height=6);self.front_preview.grid(row=0,column=0,sticky='ew',padx=(0,8))
        self.back_preview=tk.Label(previews,bg='#e0e9ed',text="Back side",height=6);self.back_preview.grid(row=0,column=1,sticky='ew')
        ttk.Button(editor,text="Import prepared 1024×1024 atlases…",command=self.import_atlases).grid(row=10,column=0,columnspan=3,sticky='w')
        ttk.Label(editor,text='1024 × 1024 px · 1:1',style='Muted.TLabel').grid(row=10,column=3,sticky='w',padx=8)

    def _build_layout(self):
        f=self.build_tab;f.columnconfigure(1,weight=1)
        ttk.Label(f,text="Build your mod",style='Heading.TLabel').grid(row=0,column=0,columnspan=3,sticky='w',pady=(0,16))
        ttk.Label(f,text="Output folder").grid(row=1,column=0,sticky='w',padx=(0,12));ttk.Entry(f,textvariable=self.output).grid(row=1,column=1,sticky='ew')
        ttk.Button(f,text="Choose…",command=self.choose_output).grid(row=1,column=2,padx=8)
        ttk.Label(f,text="Package name").grid(row=2,column=0,sticky='w',pady=12);ttk.Entry(f,textvariable=self.release).grid(row=2,column=1,sticky='ew')
        ttk.Label(f,text="Build a complete package folder from the enabled currencies and banknotes.\nZIP export is optional. Choose the game folder in Settings for deployment.\nEnable automatic installation below to deploy after a successful build.\nInstallation requires the game to be closed.",style='Muted.TLabel',wraplength=720).grid(row=3,column=0,columnspan=3,sticky='w',pady=16)
        buttons=ttk.Frame(f);buttons.grid(row=4,column=0,columnspan=3,sticky='w')
        ttk.Button(buttons,text="Validate data",command=self.check).pack(side='left')
        self.build_button=ttk.Button(buttons,text="Build folder",command=self.build_zip,style='Accent.TButton');self.build_button.pack(side='left',padx=10)
        self.progress=ttk.Progressbar(f,mode='indeterminate');self.progress.grid(row=5,column=0,columnspan=3,sticky='ew',pady=18)
        self.log=tk.Text(f,height=11,wrap='word',font=('Segoe UI',10),bg='white',fg='#294452',borderwidth=0,padx=14,pady=12);self.log.grid(row=6,column=0,columnspan=3,sticky='nsew');f.rowconfigure(6,weight=1)
        ttk.Label(f,text="Build checks cover data, images, tags and ZIP integrity.\nCheck new artwork and game balance after launching the game.",style='Muted.TLabel').grid(row=7,column=0,columnspan=3,sticky='w',pady=(12,0))

    def _composition_layout(self):
        f=self.composition_tab
        ttk.Label(f,text="Everything included in your package",style='Heading.TLabel').pack(anchor='w')
        ttk.Label(f,text="Click an Include checkbox to enable or exclude a currency or banknote.\nNative game currencies remain available; this list shows our mod contents.",style='Muted.TLabel',wraplength=780).pack(anchor='w',pady=(6,10))
        actions=ttk.Frame(f);actions.pack(fill='x',pady=(0,8))
        ttk.Button(actions,text="Include all",command=lambda:self.select_all(True)).pack(side='left')
        ttk.Button(actions,text="Exclude all",command=lambda:self.select_all(False)).pack(side='left',padx=8)
        ttk.Button(actions,text='Edit selected currency',command=lambda:self.guarded(self.edit_base_currency)).pack(side='left',padx=8)
        ttk.Button(actions,text='Reset currency edits',command=self.reset_base_currency).pack(side='left')
        rows=ttk.Frame(f);rows.pack(fill='both',expand=True)
        self.composition=ttk.Treeview(rows,columns=('included','source','details'),show='tree headings',height=9,selectmode='browse')
        self.composition.heading('#0',text="Currency / denomination");self.composition.column('#0',width=250,minwidth=190)
        for key,title,width in(('included',"Include",65),('source',"Source",110),('details',"Details",260)):
            self.composition.heading(key,text=title);self.composition.column(key,width=width,minwidth=55,anchor='center'if key=='included'else'w')
        self.composition.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(rows,orient='vertical',command=self.composition.yview);scroll.pack(side='right',fill='y');self.composition.configure(yscrollcommand=scroll.set)
        self.composition.bind('<Button-1>',self.composition_click);self.composition.bind('<space>',self.composition_space);self.composition.bind('<<TreeviewSelect>>',self.composition_preview)
        self.composition_info=tk.StringVar(value="Select a banknote to preview its artwork.")
        ttk.Label(f,textvariable=self.composition_info,style='Muted.TLabel',wraplength=800).pack(anchor='w',pady=(12,6))
        previews=ttk.Frame(f);previews.pack(fill='x');previews.columnconfigure((0,1),weight=1)
        self.composition_front=tk.Label(previews,bg='#e0e9ed',text="Front side",height=5);self.composition_front.grid(row=0,column=0,sticky='ew',padx=(0,8))
        self.composition_back=tk.Label(previews,bg='#e0e9ed',text="Back side",height=5);self.composition_back.grid(row=0,column=1,sticky='ew')

    def editing_enabled(self,enabled):
        for tab in(self.currency_tab,self.notes_tab):self.tabs.tab(tab,state='normal'if enabled else'disabled')

    def editing_currency(self):
        return self.base_edits[self.editing_base]if self.editing_base else self.currencies[self.current]if self.current is not None else None

    def base_packs(self):
        import base_edit
        return [base_edit.expanded(p,self.base_edits.get(p['id']))for p in self.base['packs']]if self.base else[]

    def new_package(self):
        core=HERE/'Template/CurrencyFramework-Core.zip'
        if not core.is_file():core=workspace()/'Build/Package/CurrencyFrameworkTools/Studio/Template/CurrencyFramework-Core.zip'
        if not core.is_file():raise ValueError('The clean mod core is missing. Extract the complete Currency Studio package.')
        self.currencies=[];self.base_edits={};self.editing_base=None;self.current=None;self.note_index=None
        self.base_selection={};self.story_choices={};self.story_widgets={};self.loaded_base_path=None
        self.base_path.set(str(core));self.refresh_list();self.table.delete(*self.table.get_children());self.clear_note();self.editing_enabled(False)
        self.load_base(silent=True);self.tabs.select(self.composition_tab);self.status.set('Empty package ready. Add your first currency; no previous mod ZIP is needed.')

    def edit_base_currency(self):
        self.store_currency();selection=self.composition.selection()
        if not selection:return
        source,index,_=self.composition_rows[selection[0]]
        if source=='new':self.show_currency(index);self.tabs.select(self.currency_tab);return
        original=self.base['packs'][index];id=original['id']
        if id not in self.base_edits:
            import base_edit
            cache=workspace()/'StudioBaseCache'/self.base['sha256']/id;cache.mkdir(parents=True,exist_ok=True)
            p={k:original[k]for k in('id','code','name','symbol','usd_rate')};p['native']=original.get('native',False);p['notes']=[]
            with package_io.open_package(self.loaded_base_path)as z:
                if original.get('icon'):
                    icon=cache/'CurrencyIcon.png';icon.write_bytes(z.read(MOD+'/CurrencyPacks/'+id+'/'+original['icon']));p['icon_image']=str(icon)
                for d in original['denominations']:
                    note={'value':d['value'],'base_tag':d['tag'],'no_uv':False,'keep_native_uv':d.get('keep_native_uv',False)}
                    for key,image_key in(('atlas','texture'),('uv_atlas','uv')):
                        dest=cache/Path(d[image_key]).name;dest.write_bytes(z.read(MOD+'/CurrencyPacks/'+id+'/'+d[image_key]));note[key]=str(dest)
                        with Image.open(dest)as im:
                            for side,box in(('front',FRONT),('back',BACK)):
                                crop=cache/(str(d['value'])+'_'+key+'_'+side+'.png');im.crop(box).save(crop);note[('uv_'if key=='uv_atlas'else'')+side]=str(crop)
                    tape=original.get('pack_tapes',{}).get(d['value'],{})
                    note['tape_donor']=tape.get('tag','').split('Denomination.')[-1]
                    note['tape_color']=base_edit.ribbon_hex(tape['color'])if'color'in tape else'';p['notes'].append(note)
            self.base_edits[id]=p
        self.current=None;self.editing_base=id;self.note_index=None;p=self.base_edits[id];self.editing_enabled(True)
        for key in('id','code','name','symbol','icon_image','usd_rate','credits'):self.vars[key].set(str(p.get(key,'')))
        for key in('id','code'):self.identity_entries[key].state(['disabled'])
        self.refresh_notes();self.show_note(0);self.tabs.select(self.currency_tab)
        self.update_native_controls()
        self.status.set('Editing base currency '+p['code']+'. Existing IDs and denominations are kept. Add a banknote for a new denomination.')

    def reset_base_currency(self):
        selection=self.composition.selection()
        if not selection:return
        source,index,_=self.composition_rows[selection[0]]
        if source!='base':return
        id=self.base['packs'][index]['id'];self.base_edits.pop(id,None);self.base_selection.pop(id,None)
        if self.editing_base==id:self.editing_base=None;self.note_index=None;self.editing_enabled(False);self.table.delete(*self.table.get_children());self.clear_note()
        self.refresh_composition();self.refresh_quests();self.status.set('Restored the original currency from the base ZIP.')

    def tab_changed(self,event=None):
        if self.tabs.select()==str(self.composition_tab):self.store_currency();self.refresh_composition()
        if self.tabs.select()==str(self.quests_tab):self.store_currency();self.refresh_quests()

    def _quests_layout(self):
        f=self.quests_tab
        ttk.Label(f,text='Story quests for your currencies',style='Heading.TLabel').pack(anchor='w')
        ttk.Label(f,text='Enable a finite story chain for each currency and choose its length (1–100).\nChapters unlock in order, with one available chapter per currency. Progress uses the game save.',style='Muted.TLabel',wraplength=830).pack(anchor='w',pady=(6,14))
        canvas=tk.Canvas(f,height=100,bg='#eef3f5',highlightthickness=0);canvas.pack(fill='x')
        scroll=ttk.Scrollbar(f,orient='vertical',command=canvas.yview);scroll.place(in_=canvas,relx=1,rely=0,relheight=1,anchor='ne');canvas.configure(yscrollcommand=scroll.set)
        self.quest_rows=ttk.Frame(canvas);window=canvas.create_window((0,0),window=self.quest_rows,anchor='nw')
        self.quest_rows.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width-20))
        ttk.Label(f,text='Generated chapters',style='Heading.TLabel').pack(anchor='w',pady=(16,8))
        preview_frame=ttk.Frame(f);preview_frame.pack(fill='both',expand=True)
        self.quest_preview=ttk.Treeview(preview_frame,columns=('currency','task','amount','level','reward'),show='headings',height=4,selectmode='browse')
        for key,label,width in(('currency','Chapter / title',310),('task','Quest type',145),('amount','Required amount',130),('level','Min. level',80),('reward','Rewards',150)):
            self.quest_preview.heading(key,text=label);self.quest_preview.column(key,width=width,minwidth=65)
        self.quest_preview.pack(side='left',fill='both',expand=True)
        bar=ttk.Scrollbar(preview_frame,orient='vertical',command=self.quest_preview.yview);bar.pack(side='right',fill='y');self.quest_preview.configure(yscrollcommand=bar.set)
        self.quest_chapters={};self.quest_preview.bind('<<TreeviewSelect>>',self.select_quest_chapter)
        editor=ttk.LabelFrame(f,text='Selected chapter',padding=8);editor.pack(fill='x',pady=(10,0))
        self.quest_fields={key:tk.StringVar()for key in('amount','kind','level')};self.quest_controls={}
        for col,(key,label,values,width)in enumerate((('amount','Amount (currency units)',('Automatic amount',)+tuple(format(n,',')for n in story_data.AMOUNTS),24),('kind','Quest type',tuple(story_data.TASK_LABELS.values()),24),('level','Minimum reputation level',tuple(str(n)for n in range(101)),24))):
            editor.columnconfigure(col,weight=1);ttk.Label(editor,text=label).grid(row=0,column=col,sticky='w',padx=4)
            control=ttk.Combobox(editor,textvariable=self.quest_fields[key],values=values,state='disabled',width=width)
            control.grid(row=1,column=col,sticky='ew',padx=4,pady=(4,0));control.bind('<<ComboboxSelected>>',lambda e:self.guarded(self.apply_quest_chapter));self.quest_controls[key]=control
        self.quest_status=tk.StringVar(value='Choose a base ZIP to configure story quests.')
        ttk.Label(f,textvariable=self.quest_status,style='Muted.TLabel',wraplength=830).pack(anchor='w',pady=(12,6))
        ttk.Label(f,text='Select a chapter above to edit it. Amounts: 5,000–350,000 in currency units, step 5,000.\nAutomatic amount preserves the original bill-count calculation. Earlier chapters must finish first.\nKeep the pack ID and chapter order stable when updating an existing save.',style='Muted.TLabel',wraplength=830).pack(anchor='w')

    def select_quest_chapter(self,event=None):
        selection=self.quest_preview.selection();item=self.quest_chapters.get(selection[0])if selection else None
        for control in self.quest_controls.values():control.configure(state='readonly'if item else'disabled')
        if not item:
            for var in self.quest_fields.values():var.set('')
            return
        pack,chapter=item;choice=self.story_choices.get(pack['id'],{});index=chapter['chapter']-1
        overrides=choice.get('chapters',[]);override=overrides[index]if index<len(overrides)else{}
        self.quest_fields['amount'].set(format(override['amount'],',')if 'amount'in override else'Automatic amount')
        self.quest_fields['kind'].set(story_data.TASK_LABELS[chapter['kind']]);self.quest_fields['level'].set(str(chapter['reputation_level']))

    def apply_quest_chapter(self):
        selection=self.quest_preview.selection()
        if not selection or selection[0]not in self.quest_chapters:return
        pack,chapter=self.quest_chapters[selection[0]];self.store_quests();choice=copy.deepcopy(self.story_choices[pack['id']])
        index=chapter['chapter']-1;overrides=choice.setdefault('chapters',[])
        while len(overrides)<=index:overrides.append({})
        row=overrides[index];amount=self.quest_fields['amount'].get()
        if amount=='Automatic amount':row.pop('amount',None)
        else:row['amount']=int(amount.replace(',',''))
        row['kind']=next(k for k,v in story_data.TASK_LABELS.items()if v==self.quest_fields['kind'].get());row['reputation_level']=int(self.quest_fields['level'].get())
        story_data.plan(pack,choice) # Reject impossible amounts before storing changes.
        self.story_choices[pack['id']]=choice;self.update_quest_preview()

    def store_quests(self):
        known={p.get('id','')for p in(self.base['packs']if self.base else[])+self.currencies}
        self.story_choices={k:v for k,v in self.story_choices.items()if k in known}
        for id,(enabled,count)in self.story_widgets.items():
            if id not in known:continue
            try:n=int(count.get())
            except ValueError:n=0
            choice=copy.deepcopy(self.story_choices.get(id,{}));choice.update(enabled=enabled.get(),count=n);self.story_choices[id]=choice

    def refresh_quests(self):
        self.store_quests();self.story_widgets={}
        for child in self.quest_rows.winfo_children():child.destroy()
        packs=(self.base['packs']if self.base else[])+self.currencies
        known={p.get('id','')for p in packs};self.story_choices={k:v for k,v in self.story_choices.items()if k in known}
        for i,p in enumerate(packs):
            choice=self.story_choices.get(p['id'],p.get('story_quests',{'enabled':False,'count':3}))
            self.story_choices.setdefault(p['id'],copy.deepcopy(choice))
            enabled=tk.BooleanVar(value=choice.get('enabled',False));count=tk.StringVar(value=str(choice.get('count',3)))
            self.story_widgets[p['id']]=(enabled,count)
            ttk.Checkbutton(self.quest_rows,text=p.get('code','')+' · '+p.get('name',''),variable=enabled,command=self.update_quest_preview).grid(row=i,column=0,sticky='w',padx=(0,18),pady=9)
            ttk.Label(self.quest_rows,text='Story quests').grid(row=i,column=1,padx=(0,8))
            ttk.Spinbox(self.quest_rows,from_=1,to=story_data.MAX_STORY_QUESTS,textvariable=count,width=6,command=self.update_quest_preview).grid(row=i,column=2)
            count.trace_add('write',lambda *args:self.update_quest_preview())
        self.update_quest_preview()

    def update_quest_preview(self):
        selection=self.quest_preview.selection();focus=selection[0]if selection else None
        self.store_quests();self.quest_preview.delete(*self.quest_preview.get_children());self.quest_chapters={}
        try:
            model={'schema_version':1,'currencies':self.currencies,'base_selection':self.base_selection,'base_edits':self.base_edits}
            packs=selected_base(model,self.base)if self.base else[]
            packs+=selected_new(model);total=0
            for p in packs:
                for chapter in story_data.plan(p,self.story_choices.get(p['id'])):
                    iid='quest:'+p['id']+':'+str(chapter['chapter']);self.quest_chapters[iid]=(p,chapter)
                    self.quest_preview.insert('','end',iid=iid,values=(chapter['title'],story_data.TASK_LABELS[chapter['kind']],format(chapter['value'],',')+' '+p['code'],chapter['reputation_level'],str(chapter['crypto'])+' crypto · '+str(chapter['reputation'])+' rep'))
                    total+=1
            supported=self.base and self.base.get('story_support',False)
            self.quest_status.set(str(total)+' story quests in this ZIP. Only included currencies and banknotes are used.'if supported else'Story quests require a 0.3.0+ base. Earlier bases can still build currencies with story quests disabled.')
        except Exception as e:self.quest_status.set(str(e))
        if focus in self.quest_chapters:self.quest_preview.selection_set(focus)
        self.select_quest_chapter()

    def base_choice(self,p):
        return self.base_selection.get(p['id'],{'enabled':True,'denominations':[d['tag']for d in p['denominations']]})

    def refresh_composition(self):
        selected=self.composition.selection();focus=selected[0]if selected else None
        self.composition.delete(*self.composition.get_children());self.composition_rows={}
        for source,packs in(('base',self.base_packs()),('new',self.currencies)):
            for i,p in enumerate(packs):
                notes=p['denominations']if source=='base'else p['notes'];choice=self.base_choice(p)if source=='base'else p
                flags=[choice.get('enabled',True)and(d['tag']in choice.get('denominations',[n['tag']for n in notes])if source=='base'else d.get('enabled',True))for d in notes]
                count=sum(flags);mark='☑'if notes and count==len(notes)else'◩'if count else'☐'
                root=source+':'+str(i);self.composition_rows[root]=(source,i,None)
                self.composition.insert('','end',iid=root,text=p.get('code','')+' · '+p.get('name',''),open=True,values=(mark,"From base"if source=='base'else"New",str(count)+' / '+str(len(notes))+" notes"))
                for j,d in enumerate(notes):
                    row=root+':'+str(j);self.composition_rows[row]=(source,i,j)
                    details="Prepared artwork and UV"if source=='base'else"Images: "+("selected"if d.get('atlas')or(d.get('front')and d.get('back'))else"not selected")
                    self.composition.insert(root,'end',iid=row,text=str(d.get('value','?'))+' '+p.get('symbol',p.get('code','')),values=('☑'if flags[j]else'☐',"From base"if source=='base'else"New",details))
        if focus in self.composition_rows:self.composition.selection_set(focus);self.composition_preview()
        else:
            self.composition_info.set('Select a banknote to preview its artwork.');self.composition_photos=[]
            self.composition_front.configure(image='',text='Front side',height=5);self.composition_back.configure(image='',text='Back side',height=5)
        if self.base:
            try:
                s=composition_summary({'currencies':self.currencies,'base_selection':self.base_selection,'base_edits':self.base_edits},self.base)
                self.counts.set('In ZIP: '+str(s['total_currencies'])+' currencies · '+str(s['slots'])+'/'+str(pile_capacity(self.base))+' denominations  |  Base '+self.base['version'])
            except Exception as e:self.counts.set(str(e))

    def select_all(self,enabled):
        self.store_currency()
        for p in self.base_packs():self.base_selection[p['id']]={'enabled':enabled,'denominations':[d['tag']for d in p['denominations']]}
        for p in self.currencies:
            p['enabled']=enabled
            for n in p['notes']:n['enabled']=enabled
        self.refresh_composition()

    def composition_click(self,event):
        row=self.composition.identify_row(event.y)
        if row and self.composition.identify_column(event.x)=='#1':
            self.composition.selection_set(row);self.toggle_composition(row);return 'break'

    def composition_space(self,event):
        selected=self.composition.selection()
        if selected:self.toggle_composition(selected[0])
        return 'break'

    def toggle_composition(self,row):
        self.store_currency();source,i,j=self.composition_rows[row]
        if source=='base':
            p=self.base_packs()[i];choice=copy.deepcopy(self.base_choice(p));tags=[d['tag']for d in p['denominations']];included=choice.get('denominations',tags)
            if j is None:choice={'enabled':not(choice.get('enabled',True)and bool(included)),'denominations':tags}
            else:
                chosen=set(included)if choice.get('enabled',True)else set();tag=tags[j]
                if tag in chosen:chosen.remove(tag)
                else:chosen.add(tag)
                choice={'enabled':True,'denominations':[t for t in tags if t in chosen]}
            self.base_selection[p['id']]=choice
        else:
            p=self.currencies[i]
            if j is None:
                enable=not(p.get('enabled',True)and any(n.get('enabled',True)for n in p['notes']));p['enabled']=enable
                if enable:
                    for n in p['notes']:n['enabled']=True
            else:
                if not p.get('enabled',True):
                    for n in p['notes']:n['enabled']=False
                    p['enabled']=True
                n=p['notes'][j];n['enabled']=not n.get('enabled',True)
        self.refresh_composition()

    def composition_preview(self,event=None):
        rows=self.composition.selection()
        if not rows or rows[0]not in self.composition_rows:return
        source,i,j=self.composition_rows[rows[0]];p=(self.base_packs()if source=='base'else self.currencies)[i]
        self.composition_info.set(p.get('name','')+' · '+p.get('code','')+" · USD per unit: "+str(p.get('usd_rate',''))+(" · From the base; included data is preserved."if source=='base'else" · Edit using the New currencies list on the left."))
        self.composition_photos=[]
        for side,label,box in(('front',self.composition_front,FRONT),('back',self.composition_back,BACK)):
            try:
                if j is None:raise ValueError('currency')
                n=(p['denominations']if source=='base'else p['notes'])[j]
                if source=='base'and p['id']in self.base_edits:
                    note=self.base_edits[p['id']]['notes'];n=next(x for x in note if x['value']==n['value'])
                    with Image.open(n.get('atlas')or n.get(side,''))as raw:im=ImageOps.exif_transpose(raw).convert('RGB')
                    if n.get('atlas'):im=im.crop(box)
                elif source=='base':
                    with package_io.open_package(self.loaded_base_path)as z:
                        with Image.open(io.BytesIO(z.read(MOD+'/CurrencyPacks/'+p['id']+'/'+n['texture'])))as raw:im=raw.convert('RGB').crop(box)
                else:
                    with Image.open(n.get('atlas')or n.get(side,''))as raw:im=ImageOps.exif_transpose(raw).convert('RGB')
                    if n.get('atlas'):im=im.crop(box)
                im.thumbnail((330,110),Image.Resampling.LANCZOS);photo=ImageTk.PhotoImage(im);self.composition_photos.append(photo);label.configure(image=photo,text='',height=110)
            except Exception:label.configure(image='',text="Front side"if side=='front'else"Back side",height=5)

    def guarded(self,fn):
        try:return fn()
        except Exception as e:messagebox.showerror('Currency Studio',str(e),parent=self);self.status.set(str(e));return None

    def about_text(self):
        return 'Currency Studio\nVersion '+VERSION+'\n\nCreated by '+CREATOR+'\n\nCurrency authoring and ZIP builder for Cash Cleaner Simulator.\nShared pile reserve: up to 64 custom denominations.\nThe selected base ZIP determines the available capacity.'

    def about(self):messagebox.showinfo('About Currency Studio',self.about_text(),parent=self)

    def choose_base(self):
        p=filedialog.askopenfilename(title="Currency Framework base, 0.2.0+",filetypes=[("Currency Framework mod",'*.zip')])
        if p:self.base_path.set(p);self.guarded(self.load_base)
    def update_base_display(self,*args):
        value=self.base_path.get()
        if not value:self.base_display.set('');return
        path=Path(value).resolve()
        cores=(HERE/'Template/CurrencyFramework-Core.zip',workspace()/'Build/Package/CurrencyFrameworkTools/Studio/Template/CurrencyFramework-Core.zip')
        if any(path==p.resolve()for p in cores):caption='Built-in core'
        elif path.is_relative_to((workspace()/'StudioImportCache').resolve()):caption='Combined ZIPs'
        else:caption=value
        self.base_display.set(caption)
    def resolve_import_conflict(self,existing,incoming,source):
        answer=messagebox.askyesnocancel('Choose currency version',existing['code']+' already has a different version in this project.\n\nUse the version from '+source.name+'?\n\nYes: use imported currency and reset its project edits and quest overrides.\nNo: keep the version and edits already in the project.\nCancel: stop this entire import.',parent=self)
        return 'cancel'if answer is None else'replace'if answer else'keep'
    def import_zips(self,paths=None):
        if paths is None:paths=filedialog.askopenfilenames(title='Import Currency Framework mod ZIPs',filetypes=[('Currency Framework mod','*.zip')])
        if not paths:return None
        self.store_currency();self.store_quests();base_path=self.base_path.get()
        if not base_path:
            core=HERE/'Template/CurrencyFramework-Core.zip'
            if not core.is_file():core=workspace()/'Build/Package/CurrencyFrameworkTools/Studio/Template/CurrencyFramework-Core.zip'
            if not core.is_file():raise ValueError('The clean mod core is missing. Extract the complete Currency Studio package.')
            base_path=str(core)
        def progress(text):self.status.set(text);self.update_idletasks()
        result=zip_import.merge(base_path,paths,workspace()/'StudioImportCache',self.resolve_import_conflict,reserved=self.currencies,progress=progress)
        if result is None:self.status.set('Import cancelled. Project contents kept.');return None
        base=base_info(result['zip'])
        for id in result['replaced']:
            self.base_selection.pop(id,None);self.base_edits.pop(id,None);self.story_choices.pop(id,None)
        # Commit once after every ZIP and conflict choice has succeeded.
        self.story_widgets={};self.editing_base=None;self.current=None;self.note_index=None
        self.base=base;self.base_path.set(result['zip']);self.loaded_base_path=str(Path(result['zip']).resolve())
        self.table.delete(*self.table.get_children());self.clear_note();self.editing_enabled(False)
        self.refresh_list();self.refresh_composition();self.refresh_quests();self.tabs.select(self.composition_tab)
        self.status.set('ZIPs imported: '+str(result['currencies'])+' base currencies, '+str(result['slots'])+' banknotes. Identical duplicates skipped: '+str(len(result['duplicates']))+'. Review ZIP contents, then Save project or Build ZIP.')
        return result
    def load_base(self,silent=False):
        path=str(Path(self.base_path.get()).resolve());base=base_info(path)
        if self.loaded_base_path is not None and self.loaded_base_path!=path:
            self.base_selection={};self.story_choices={};self.story_widgets={};self.base_edits={};self.editing_base=None
        self.base=base;self.loaded_base_path=path;self.refresh_composition();self.refresh_quests()
        if not silent:self.status.set("Base verified. Choose the currencies and banknotes in ZIP contents.")
    def choose_output(self):
        p=filedialog.askdirectory(title="Choose ZIP output folder")
        if p:self.output.set(p)
    def add_currency(self):
        self.store_currency();n=len(self.currencies)+1
        self.currencies.append({'id':'Currency'+str(n),'code':'NEW'+str(n),'name':"New currency",'symbol':'NEW'+str(n),'usd_rate':1.0,'notes':[],'credits':''})
        self.show_currency(len(self.currencies)-1);self.tabs.select(self.currency_tab);self.refresh_composition();self.refresh_quests()
    def remove_currency(self):
        if self.current is None:return
        self.story_choices.pop(self.currencies[self.current]['id'],None);self.story_widgets.pop(self.currencies[self.current]['id'],None)
        del self.currencies[self.current];self.current=None;self.note_index=None
        if self.currencies:self.show_currency(0)
        else:
            self.refresh_list();self.table.delete(*self.table.get_children());self.editing_enabled(False)
            for var in self.vars.values():var.set('')
            self.clear_note();self.tabs.select(self.composition_tab);self.status.set("Currency removed from this project.")
        self.refresh_composition();self.refresh_quests()
    def refresh_list(self):
        self.list.delete(0,'end')
        for p in self.currencies:self.list.insert('end',('[Game] 'if p.get('native')else'')+p['code']+'  ·  '+str(len(p['notes']))+" notes")
        if self.current is not None:self.list.selection_set(self.current)
    def select_currency(self,event=None):
        selected=self.list.curselection()
        if selected:
            if selected[0]!=self.current:self.store_currency();self.show_currency(selected[0])
            self.tabs.select(self.currency_tab)
    def store_currency(self):
        p=self.editing_currency()
        if p is None:return
        self.store_note()
        for key in(('name','symbol','icon_image','credits')if self.editing_base else('id','code','name','symbol','icon_image','credits')):p[key]=self.vars[key].get().strip()
        try:p['usd_rate']=float(self.vars['usd_rate'].get().replace(',','.'))
        except ValueError:p['usd_rate']=0
    def show_currency(self,index):
        self.editing_base=None
        for key in('id','code'):self.identity_entries[key].state(['!disabled'])
        self.editing_enabled(True);self.current=index;self.note_index=None;p=self.currencies[index]
        for key in('id','code','name','symbol','icon_image','usd_rate','credits'):self.vars[key].set(str(p.get(key,'')))
        self.refresh_list();self.refresh_notes()
        if p['notes']:self.show_note(0)
        else:self.clear_note()
        self.update_native_controls()
    def clear_note(self):
        self.value_entry.state(['!disabled'])
        for key in('value','front','back','uv_front','uv_back','atlas','uv_atlas','tape_color'):self.vars[key].set('')
        self.vars['tape_donor'].set("Auto");self.no_uv.set(True);self.keep_native_uv.set(False);self.preview()
    def add_note(self):
        if self.editing_currency()is None:self.add_currency()
        self.store_note();p=self.editing_currency();notes=p['notes'];notes.append({'value':1 if not notes else max(n['value']for n in notes)+1,'no_uv':True})
        if self.editing_base and p['id']in self.base_selection:self.base_selection[p['id']].setdefault('denominations',[]).append('Object.Property.Denomination.'+p['code']+'.'+str(notes[-1]['value']))
        self.show_note(len(notes)-1)
    def remove_note(self):
        p=self.editing_currency()
        if p is None or self.note_index is None:return
        note=p['notes'][self.note_index]
        if note.get('base_tag'):
            pack=next(x for x in self.base_packs()if x['id']==p['id']);choice=copy.deepcopy(self.base_choice(pack));choice['denominations']=[t for t in choice['denominations']if t!=note['base_tag']];self.base_selection[p['id']]=choice
            self.status.set('Existing banknote excluded from ZIP contents. Its identity remains in the project.');return
        if self.editing_base and p['id']in self.base_selection:
            choice=self.base_selection[p['id']];tag='Object.Property.Denomination.'+p['code']+'.'+str(note['value']);choice['denominations']=[t for t in choice.get('denominations',[])if t!=tag]
        del p['notes'][self.note_index];self.note_index=None;self.refresh_notes();self.clear_note()
    def store_note(self):
        p=self.editing_currency()
        if p is None or self.note_index is None:return
        n=p['notes'][self.note_index]
        previous=n['value']
        for key in('front','back','uv_front','uv_back','atlas','uv_atlas','tape_color'):n[key]=self.vars[key].get().strip()
        try:n['value']=n['value']if n.get('base_tag')else int(self.vars['value'].get())
        except ValueError:n['value']=0
        if self.editing_base and not n.get('base_tag')and previous!=n['value']and p['id']in self.base_selection:
            choice=self.base_selection[p['id']];prefix='Object.Property.Denomination.'+p['code']+'.'
            choice['denominations']=[prefix+str(n['value'])if t==prefix+str(previous)else t for t in choice.get('denominations',[])]
        n['tape_donor']=''if self.vars['tape_donor'].get()=="Auto"else self.vars['tape_donor'].get();n['no_uv']=self.no_uv.get()
        from native_currencies import CATALOG
        n['keep_native_uv']=bool(p.get('native')and n['value']in CATALOG[p['code']]['values']and self.keep_native_uv.get()and not n['no_uv'])
    def show_note(self,index):
        self.note_index=index;n=self.editing_currency()['notes'][index]
        self.value_entry.state(['disabled']if n.get('base_tag')else['!disabled'])
        for key in('value','front','back','uv_front','uv_back','atlas','uv_atlas','tape_color'):self.vars[key].set(str(n.get(key,'')))
        self.vars['tape_donor'].set(n.get('tape_donor')or"Auto");self.no_uv.set(n.get('no_uv',True));self.refresh_notes();self.table.selection_set(str(index));self.preview()
        self.keep_native_uv.set(n.get('keep_native_uv',False));self.update_native_controls()
    def select_note(self,event=None):
        rows=self.table.selection()
        if rows and int(rows[0])!=self.note_index:self.store_note();self.show_note(int(rows[0]))
    def refresh_notes(self):
        self.table.delete(*self.table.get_children())
        p=self.editing_currency()
        if p is None:return
        for i,n in enumerate(p['notes']):self.table.insert('','end',iid=str(i),values=(n['value'],"Prepared atlas"if n.get('atlas')else"Front and back"if n.get('front')and n.get('back')else"Choose images",n.get('tape_color')or n.get('tape_donor')or"Game color · auto"))
        self.refresh_list()
    def apply_note(self):
        self.store_note();self.refresh_notes();self.preview();self.status.set("Banknote updated in the project.")
    def choose_image(self,key):
        p=filedialog.askopenfilename(title="Choose an image",filetypes=[("Images",'*.png *.jpg *.jpeg *.bmp *.tif *.tiff')])
        if p and key.startswith('uv_'):self.keep_native_uv.set(False);self.no_uv.set(False)
        if p:self.vars[key].set(p);self.vars['uv_atlas'if key.startswith('uv_')else'atlas'].set('');self.preview()
    def choose_icon(self):
        from currency_icons import validate_icon
        path=filedialog.askopenfilename(title='Currency icon · square PNG · recommended 128 × 128 px',filetypes=[('PNG','*.png')])
        if path:validate_icon(path);self.vars['icon_image'].set(path)
    def preview_icon(self,*args):
        from currency_icons import make_icon
        try:
            path=make_icon(self.vars['symbol'].get(),workspace()/'StudioIconPreview/CurrencyIcon.png',self.vars['icon_image'].get())
            with Image.open(path)as image:self.icon_photo=ImageTk.PhotoImage(image.resize((55,55),Image.Resampling.LANCZOS))
            self.icon_preview.configure(image=self.icon_photo,text='')
        except Exception:self.icon_preview.configure(image='',text='Icon preview')
    def choose_color(self):
        result=colorchooser.askcolor(color=self.vars['tape_color'].get()or'#65ad80',title="Ribbon stripe color",parent=self)
        if result[1]:self.vars['tape_color'].set(result[1])
    def import_atlases(self):
        p=filedialog.askopenfilename(title="Prepared banknote RGB atlas, 1024×1024",filetypes=[('PNG','*.png')])
        if not p:return
        self.vars['atlas'].set(p)
        uv=filedialog.askopenfilename(title="UV atlas — cancel if this banknote has no UV artwork",filetypes=[('PNG','*.png')])
        self.vars['uv_atlas'].set(uv);self.no_uv.set(not bool(uv));self.keep_native_uv.set(False);self.preview()
    def preview(self):
        self.photos=[]
        for side,label in(('front',self.front_preview),('back',self.back_preview)):
            try:
                path=self.vars['atlas'].get()or self.vars[side].get()
                with Image.open(path)as raw:
                    im=ImageOps.exif_transpose(raw).convert('RGB')
                    if self.vars['atlas'].get():im=im.crop((8,6,1016,436)if side=='front'else(8,446,1016,876))
                    im.thumbnail((330,115),Image.Resampling.LANCZOS);photo=ImageTk.PhotoImage(im)
                self.photos.append(photo);label.configure(image=photo,text='',height=115)
            except Exception:label.configure(image='',text="Front side"if side=='front'else"Back side",height=6)
    def project(self):self.store_currency();self.store_quests();return {'schema_version':1,'currencies':copy.deepcopy(self.currencies),'base_selection':copy.deepcopy(self.base_selection),'base_edits':copy.deepcopy(self.base_edits),'story_quests':copy.deepcopy(self.story_choices)}
    def check(self):
        def run():
            self.store_currency();self.load_base(silent=True);p=self.project();result=validate_project(p,self.base);self.status.set('Validated: ZIP includes '+str(result['total_currencies'])+' currencies and '+str(result['slots'])+' denominations; '+str(result['slots'])+'/'+str(pile_capacity(self.base))+' pile slots used.');return p
        return self.guarded(run)
    def save_project(self):
        p=self.project();path=filedialog.asksaveasfilename(title="Save project with image copies",defaultextension='.json',filetypes=[("Currency Studio project",'*.json')])
        if not path:return
        def run():
            target=Path(path);assets=target.parent/(target.stem+'.assets');assets.mkdir(exist_ok=True)
            for currency in p['currencies']+list(p.get('base_edits',{}).values()):
                if currency.get('icon_image'):
                    src=Path(currency['icon_image']);dest=assets/(sha(src)[:20]+'.png')
                    if src.resolve()!=dest.resolve():shutil.copy2(src,dest)
                    currency['icon_image']=dest.relative_to(target.parent).as_posix()
                for note in currency['notes']:
                    for key in('front','back','uv_front','uv_back','atlas','uv_atlas'):
                        if note.get(key)and Path(note[key]).is_file():
                            src=Path(note[key]);dest=assets/(sha(src)[:20]+src.suffix.lower())
                            if src.resolve()!=dest.resolve():shutil.copy2(src,dest)
                            note[key]=dest.relative_to(target.parent).as_posix()
            base_path=self.base_path.get()
            if base_path:
                src=Path(base_path);dest=package_io.save_base(src,assets)
                base_path=dest.relative_to(target.parent).as_posix()
            p.update(base_zip=base_path,output=self.output.get(),release=self.release.get());target.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8');self.status.set("Project, base ZIP and image copies saved: "+target.name)
        self.guarded(run)
    def open_project(self):
        name=filedialog.askopenfilename(title="Open project",filetypes=[("Currency Studio project",'*.json')])
        if not name:return
        def run():
            p=json.loads(Path(name).read_text(encoding='utf-8-sig'))
            if p.get('schema_version')!=1 or not isinstance(p.get('currencies'),list):raise ValueError("Invalid project format")
            if p.get('base_zip')and not Path(p['base_zip']).is_absolute():p['base_zip']=str((Path(name).parent/p['base_zip']).resolve())
            for currency in p['currencies']+list(p.get('base_edits',{}).values()):
                if currency.get('icon_image')and not Path(currency['icon_image']).is_absolute():currency['icon_image']=str((Path(name).parent/currency['icon_image']).resolve())
                for note in currency['notes']:
                    for key in('front','back','uv_front','uv_back','atlas','uv_atlas'):
                        if note.get(key)and not Path(note[key]).is_absolute():note[key]=str((Path(name).parent/note[key]).resolve())
            self.currencies=p['currencies'];self.base_edits=p.get('base_edits',{});self.editing_base=None;self.base_selection=p.get('base_selection',{});self.story_choices=p.get('story_quests',{});self.story_widgets={};self.current=None;self.note_index=None;self.loaded_base_path=None
            for var,key in((self.base_path,'base_zip'),(self.output,'output'),(self.release,'release')):
                if p.get(key):var.set(p[key])
            self.refresh_list();self.table.delete(*self.table.get_children())
            if self.currencies:self.show_currency(0)
            else:self.editing_enabled(False)
            self.load_base(silent=True);self.tabs.select(self.composition_tab)
            self.status.set("Project opened: "+Path(name).name)
        self.guarded(run)
    def build_zip(self):
        if self._game_busy:return
        p=self.check()
        if p is None:return
        auto=self.auto_install.get();game=self.game_path.get();export=self.export_zip.get()
        if auto:
            try:self.require_game();game_install.require_closed()
            except Exception as e:messagebox.showerror('Installation',str(e),parent=self);return
        archive=self.base_path.get();output=self.output.get();release=self.release.get();self.tabs.select(self.build_tab);self.build_button.state(['disabled']);self.progress.start(12);self.log.delete('1.0','end')
        def worker():
            try:
                progress=lambda s:self.events.put(('progress',s))
                result=build(p,archive,output,release,progress,export_zip=export)
                if auto:
                    try:result['installation']=game_install.deploy(game,result['folder'],self.game_cache,progress)
                    except Exception as e:result['install_error']=str(e)
                self.events.put(('done',result))
            except Exception as e:self.events.put(('error',str(e)))
        self.set_game_busy(True)
        threading.Thread(target=worker,daemon=True).start()
    def _events(self):
        try:
            while True:
                kind,data=self.events.get_nowait()
                if kind=='progress':self.log.insert('end',data+'\n');self.log.see('end');self.status.set(data)
                else:
                    self.progress.stop();self.set_game_busy(False)
                    if kind=='done':self.finished_build(data)
                    elif kind=='game-done':self.finished_game(data)
                    else:self.status.set(data);self.log.insert('end',"Error: "+data+'\n');messagebox.showerror("Build failed",data,parent=self)
        except queue.Empty:pass
        self.after(100,self._events)

if __name__=='__main__':
    if any(arg in sys.argv for arg in('--build-project','--install-package','--clean-mod')):
        import studio_cli
        raise SystemExit(studio_cli.main())
    Studio().mainloop()
