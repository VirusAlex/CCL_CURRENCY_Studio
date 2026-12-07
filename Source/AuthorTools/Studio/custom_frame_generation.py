"""Configure and package replacement artwork for the two collection frame variants."""
import hashlib
import shutil
from pathlib import Path

from PIL import Image

from currency_data import DataError
from native_currencies import frame_values
import custom_frame_layout

ARTWORK = {
    'regular': 'Regular banknote frame',
    'collectible': 'Collectible banknote frame',
}
ARTWORK_DIR = 'CollectionFrames'
RUNTIME_SCRIPTS = ('CFFrames.lua', 'CFCustomFrames.lua')


def editor(parent, mode):
    from tkinter import StringVar, filedialog, ttk

    fields = ttk.Frame(parent)
    fields.columnconfigure(1, weight=1)
    images = {}

    def choose(variable):
        path = filedialog.askopenfilename(parent=parent, title='Choose frame artwork',
                                         filetypes=[('PNG images', '*.png')])
        if path:
            variable.set(path)

    for row, (kind, label) in enumerate(ARTWORK.items()):
        variable = images[kind] = StringVar(master=parent)
        ttk.Label(fields, text=label).grid(row=row, column=0, sticky='w', padx=(0, 8), pady=4)
        ttk.Entry(fields, textvariable=variable).grid(row=row, column=1, sticky='ew', pady=4)
        ttk.Button(fields, text='Browse…', command=lambda v=variable: choose(v)).grid(
            row=row, column=2, padx=(8, 0), pady=4)
    ttk.Label(fields, text='PNG recommended size for both frames: 2048 × 2048 px.',
              style='Muted.TLabel').grid(row=len(ARTWORK), column=0, columnspan=3, sticky='w')

    layout = custom_frame_layout.LayoutEditor(fields, images)
    # The artwork fields use grid, so the layout editor needs a separate row.
    layout.panel.grid(row=len(ARTWORK) + 1, column=0, columnspan=3, sticky='w')

    def show_fields(*_):
        if mode.get() == 'custom':
            fields.pack(fill='x', pady=(12, 0))
        else:
            fields.pack_forget()

    mode.trace_add('write', show_fields)
    show_fields()
    return images, layout


def read_settings(project):
    settings = project.get('collection_frame', {})
    if not isinstance(settings, dict) or settings.get('mode', 'existing') not in ('existing', 'custom'):
        raise DataError('Invalid Collection Frame generation mode')
    if any(not isinstance(settings.get(kind, ''), str) for kind in ARTWORK):
        raise DataError('Invalid Collection Frame image path')
    return settings


def restore(project, mode, images):
    settings = read_settings(project)
    mode.set(settings.get('mode', 'existing'))
    for kind, variable in images.items():
        variable.set(settings.get(kind, ''))


def store(currency, mode, images):
    currency.setdefault('collection_frame', {}).update(mode=mode.get(), **{k: v.get() for k, v in images.items()})


def currencies(project):
    return project.get('currencies', []) + list(project.get('base_edits', {}).values())


def resolve_paths(project, directory):
    legacy = read_settings(project)
    for currency in currencies(project):
        if legacy:
            currency.setdefault('collection_frame', legacy.copy())
        settings = read_settings(currency)
        for kind in ARTWORK:
            value = settings.get(kind)
            if value and not Path(value).is_absolute():
                settings[kind] = str((directory / value).resolve())
    project.pop('collection_frame', None)


def copy_project_images(project, directory, assets):
    for currency in currencies(project):
        settings = read_settings(currency)
        for kind in ARTWORK:
            if settings.get(kind):
                source = Path(settings[kind])
                if not source.is_file():
                    raise DataError(f"{currency['code']}: {ARTWORK[kind]} image was not found")
                digest = hashlib.sha256(source.read_bytes()).hexdigest()[:20]
                destination = assets / f'{digest}.png'
                if source.resolve() != destination.resolve():
                    shutil.copy2(source, destination)
                settings[kind] = destination.relative_to(directory).as_posix()


def import_artwork(currency, package, mod, cache):
    settings = {}
    files = set(package.namelist())
    for kind in ARTWORK:
        name = f'{ARTWORK_DIR}/{kind}.png'
        scoped = f"{mod}/CurrencyPacks/{currency['id']}/{name}"
        legacy = f'{mod}/{name}'
        source = scoped if scoped in files else legacy
        if source in files:
            destination = cache / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(package.read(source))
            settings[kind] = str(destination)
    if settings:
        currency['collection_frame'] = {'mode': 'custom', **settings}


def build_inputs(settings, code):
    images = {}
    if settings.get('mode', 'existing') == 'custom':
        for kind, label in ARTWORK.items():
            value = settings.get(kind)
            if not value:
                raise DataError(f'{code}: Choose a PNG image for the {label.lower()}')
            try:
                with Image.open(value) as source:
                    if source.format != 'PNG':
                        raise ValueError('Expected PNG')
                    images[kind] = source.convert('RGBA')
            except (OSError, ValueError, Image.DecompressionBombError) as error:
                raise DataError(f'{code}: Cannot read the {label.lower()} PNG: {value}') from error
    return images


def stage_artwork(mod, project, packs, base_packs):
    drafts = {currency['id']: currency for currency in currencies(project)}
    legacy = read_settings(project)
    legacy_dir = mod / ARTWORK_DIR
    has_artwork = False
    for pack in packs:
        pack_id = pack['id']
        directory = mod / 'CurrencyPacks' / pack_id / ARTWORK_DIR
        draft = drafts.get(pack_id, {})
        if 'collection_frame' in draft or legacy:
            images = build_inputs(read_settings(draft) if 'collection_frame' in draft else legacy, pack['code'])
            for kind in ARTWORK:
                target = directory / f'{kind}.png'
                if kind in images:
                    directory.mkdir(exist_ok=True)
                    images[kind].save(target)
                else:
                    target.unlink(missing_ok=True)
        elif pack_id in base_packs:
            for kind in ARTWORK:
                source = legacy_dir / f'{kind}.png'
                target = directory / source.name
                if source.is_file() and not target.is_file():
                    directory.mkdir(exist_ok=True)
                    shutil.copy2(source, target)
        for kind, filename in custom_frame_layout.LAYOUT_FILES.items():
            layout_path = directory / filename
            if not (directory / f'{kind}.png').is_file():
                layout_path.unlink(missing_ok=True)
            elif 'collection_frame' in draft or legacy:
                settings = read_settings(draft) if 'collection_frame' in draft else legacy
                custom_frame_layout.stage(layout_path, draft, settings, frame_values(pack, kind == 'collectible'),
                                          pack['code'], kind)
        has_artwork |= any((directory / f'{kind}.png').is_file() for kind in ARTWORK)

    for kind in ARTWORK:
        (legacy_dir / f'{kind}.png').unlink(missing_ok=True)
    scripts = mod / 'Scripts'
    if not has_artwork:
        (scripts / 'CFCustomFrames.lua').unlink(missing_ok=True)

    studio = Path(__file__).resolve().parent
    runtime = studio / 'FrameRuntime' if '__compiled__' in globals() else studio.parents[1] / 'Scripts'
    runtime_scripts = RUNTIME_SCRIPTS if has_artwork else ('CFFrames.lua',)
    if any(not (runtime / name).is_file() for name in runtime_scripts):
        raise DataError('Collection frame scripts are missing from this Studio installation')
    for name in runtime_scripts:
        shutil.copy2(runtime / name, scripts / name)
