"""Square white/alpha currency masks, tinted by the game's native screen image."""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from currency_data import DataError

SIZE=128
FILENAME='CurrencyIcon.png'

def font_for_symbol(text):
    fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    for name in('segoeui.ttf','arial.ttf','seguisym.ttf','tahoma.ttf','cambria.ttc'):
        path=fonts/name
        if not path.is_file():continue
        font=ImageFont.truetype(str(path),96)
        def glyph(char):
            mask=font.getmask(char);return mask.size,bytes(mask)
        missing=glyph('\uffff')
        if all(char.isspace()or glyph(char)!=missing for char in text):return path
    raise DataError('The installed fonts cannot draw this symbol. Choose a currency icon PNG.')

def validate_icon(path):
    if not path:return
    try:
        with Image.open(path)as image:
            if image.format!='PNG' or image.width!=image.height or not 1<=image.width<=4096:
                raise DataError('Currency icon: choose a square PNG, up to 4096 × 4096 px; recommended 128 × 128 px.')
            image.load()
            if not image.convert('RGBA').getchannel('A').getbbox():raise DataError('Currency icon is fully transparent.')
    except DataError:raise
    except Exception as error:raise DataError('Cannot read currency icon: '+str(error))from error

def make_icon(symbol,destination,source=''):
    """Preserve supplied artwork; auto masks use installed Windows Unicode fonts."""
    validate_icon(source)
    if source:
        with Image.open(source)as raw:image=ImageOps.exif_transpose(raw).convert('RGBA').resize((SIZE,SIZE),Image.Resampling.LANCZOS)
    else:
        text=str(symbol).strip()
        if not text or len(text)>32:raise DataError('Use 1–32 characters for an automatic currency icon, or choose a PNG.')
        font_path=font_for_symbol(text)
        scale=4;image=Image.new('RGBA',(SIZE*scale,SIZE*scale),(255,255,255,0));draw=ImageDraw.Draw(image)
        font=ImageFont.truetype(str(font_path),96*scale)
        box=draw.textbbox((0,0),text,font=font);width=max(1,box[2]-box[0]);height=max(1,box[3]-box[1])
        font=ImageFont.truetype(str(font_path),max(1,int(96*scale*min(104*scale/width,104*scale/height))))
        box=draw.textbbox((0,0),text,font=font)
        draw.text(((SIZE*scale-box[2]+box[0])/2-box[0],(SIZE*scale-box[3]+box[1])/2-box[1]),text,font=font,fill='white')
        image=image.resize((SIZE,SIZE),Image.Resampling.LANCZOS)
    destination=Path(destination);destination.parent.mkdir(parents=True,exist_ok=True);image.save(destination)
    return destination
