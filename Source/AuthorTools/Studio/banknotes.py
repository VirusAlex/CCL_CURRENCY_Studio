"""Authoring identity includes rarity; the game's denomination tag does not."""
def identity(note):return note['value'],bool(note.get('collectible',False))
def key(note,root=''):
 return (note.get('base_tag')or note.get('tag')or root+'.'+str(note['value']))+('#Collectible'if note.get('collectible',False)else'')
def label(note):return str(note['value'])+(' · Collectible'if note.get('collectible',False)else'')
def stem(value,collectible=False):return str(value)+('_Collectible'if collectible else'')
def slot_count(notes):return len({n['value']for n in notes})
def frame_marker(code,collectible=False):
 if not collectible:return code.ljust(16,'_')
 n=2166136261
 for b in ('collectible:'+code).encode():n=((n^b)*16777619)&0xffffffff
 return ('R'+format(n,'08X')).ljust(16,'_')
