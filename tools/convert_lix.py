#!/usr/bin/env python3
"""Lix-Daten (CC0) in kompakte GeoLemminge-Ressourcen umwandeln.

Wichtig: Dieses Skript liest nur Bild- und Leveldaten. Es fuehrt keinen
Upstream-Code aus und veraendert den Lix-Quellbaum nicht.
"""
from PIL import Image
import os, re, json, hashlib

ROOT = os.path.expanduser('~/workspace/LixD-inspect')
OUT = os.path.expanduser('~/workspace/freegeos-geolix/GeoLemminge')
PREVIEW = os.path.expanduser('~/workspace/freegeos-geolix/bilder')
W, H = 640, 400  # maximale Levelhoehe; jedes Level hat seine eigene
MAGENTA = (255, 0, 255)

# ---------------------------------------------------------------------------
# Kleine Helfer fuer das GEOS-PackBits-Format (je Bildzeile)
# ---------------------------------------------------------------------------

def packbits(row):
    """Eine Zeile als GEOS-PackBits kodieren.

    Steuerbyte 0..127: so viele plus ein Literalbytes folgen.
    Steuerbyte 129..255: das folgende Byte wird 257-Steuerbyte-mal wiederholt.
    """
    out = bytearray(); i = 0
    while i < len(row):
        run = 1
        while i + run < len(row) and row[i+run] == row[i] and run < 128:
            run += 1
        if run >= 3:
            out += bytes([257-run, row[i]]); i += run
        else:
            start = i; i += run
            while i < len(row) and i-start < 128:
                r = 1
                while i+r < len(row) and row[i+r] == row[i] and r < 3:
                    r += 1
                if r >= 3:
                    break
                i += r
            lit = bytes(row[start:i])
            out.append(len(lit)-1); out += lit
    return bytes(out)

def byte_lines(data, indent='        '):
    lines=[]
    for i in range(0,len(data),16):
        lines.append(indent + ', '.join('0x%02x'%b for b in data[i:i+16]) + ',')
    return '\n'.join(lines)

def bitmap_chunk(name, img, palette, mask=None, fourbit=False):
    """@chunk fuer eine 8-Bit-Palette-Bitmap mit PackBits erzeugen.

    img ist ein P-Bild, palette eine Liste aus RGB-Tripeln. Bei mask
    (L-Bild, 255 = sichtbar) steht je Zeile zuerst die Maske und dann
    die Bilddaten; die ganze Zeile wird gemeinsam PackBits-kodiert.
    """
    w,h = img.size
    pix = list(img.getdata())
    rows=[]
    for y in range(h):
        row = bytearray()
        if mask is not None:
            mp = list(mask.crop((0,y,w,y+1)).getdata())
            for x in range(0,w,8):
                v=0
                for k in range(8):
                    if x+k < w and mp[x+k]: v |= 0x80>>k
                row.append(v)
        if fourbit:
            # Zwei Punkte je Byte (16-Farben-Palette): halbiert
            # die Levelbilder. Mit 8 Bit wurde die .geo so
            # gross, dass FreeGEOS KR-16 (Speicher voll) meldete.
            for x in range(0,w,2):
                a=pix[y*w+x]&15
                b=pix[y*w+x+1]&15 if x+1<w else 0
                row.append((a<<4)|b)
        else:
            row += bytes(pix[y*w:(y+1)*w])
        rows.append(packbits(row))
    data=b''.join(rows)
    pal_bytes = b''.join(bytes(c) for c in palette)
    type_flags = 'BMT_COMPLEX | BMT_PALETTE | ' + ('BMF_4BIT' if fourbit else 'BMF_8BIT') + (' | BMT_MASK' if mask is not None else '')
    # CBitmap ist 20 Byte; danach Farbzahl und Palettenbytes.
    data_offset = 20 + 2 + len(pal_bytes)
    return f"""typedef struct {{ CBitmap h; word palCount; byte pal[{len(palette)*3}]; byte data[{len(data)}]; }} {name}Bmp;
@chunk {name}Bmp {name} = {{
    {{{{{w}, {h}, BMC_PACKBITS, {type_flags}}}, 0, {h}, 0, {data_offset}, 20, 72, 72}},
    {len(palette)},
    {{ {', '.join(str(b) for b in pal_bytes)} }},
    {{
{byte_lines(data)}
    }}
}};
""", len(data)

def quantize(img, colors=32):
    q = img.quantize(colors=colors, method=Image.MEDIANCUT)
    pal = q.getpalette()[:colors*3]
    return q, [tuple(pal[i:i+3]) for i in range(0,len(pal),3)]

# ---------------------------------------------------------------------------
# Level aus Tiles zusammensetzen
# ---------------------------------------------------------------------------

def load_tile(name):
    im = Image.open(os.path.join(ROOT,'images',name+'.png')).convert('RGBA')
    # Gadgets sind Animationsstreifen mit 1 Pixel Rand/Trennung.
    if name.endswith('.H'):
        im = im.crop((1,1,33,33))
    elif name.endswith('.G'):
        im = im.crop((1,1,65,65))
    elif name.endswith('.T'):
        im = im.crop((1,1,34,33))
    return im

def compose(placements, height):
    """Tiles in Levelbild plus Kollisionsmasken zusammensetzen.

    Modifikatoren der Level-Dateien: f = spiegeln, r/rr/rrr =
    drehen, d = dunkel (Hintergrund-Dekoration ohne Kollision,
    wird abgedunkelt gezeichnet). Gadgets (.H Eingang, .G
    Ausgang, .T Falle) und Stahl (.S) werden an der Endung
    erkannt; das gilt fuer alle Tilesets (geoo, matt, simon,
    amanda), weil die Level-Dateien die Endungen tragen.
    """
    canvas = Image.new('RGB',(W,height),(0,0,0))
    solid = bytearray(W*height); steel = bytearray(W*height)
    for name,x,y,mod in placements:
        im = load_tile(name)
        if 'f' in mod:
            im = im.transpose(Image.FLIP_TOP_BOTTOM)
        for _ in range(mod.count('r')):
            im = im.transpose(Image.ROTATE_270)
        gadget = name.endswith(('.H','.G','.T','.W'))
        is_steel = name.endswith('.S')
        dark = 'd' in mod
        for yy in range(im.height):
            for xx in range(im.width):
                r,g,b,a = im.getpixel((xx,yy)); X,Y=x+xx,y+yy
                if not (0<=X<W and 0<=Y<height): continue
                if (r,g,b)==MAGENTA or a<128: continue
                if dark:
                    r,g,b = r//2, g//2, b//2
                canvas.putpixel((X,Y),(r,g,b))
                if not gadget and not dark:
                    solid[Y*W+X]=1
                    if is_steel: steel[Y*W+X]=1
                    # Ein spaeteres normales Tile ueber Stahl macht die
                    # Stelle wieder zerstoerbar (wie in Lix: Reihenfolge zaehlt).
                    elif steel[Y*W+X]: steel[Y*W+X]=0
    return canvas,solid,steel

SKILL_KEYS = {'BLOCKER':0,'BUILDER':1,'BASHER':2,'DIGGER':3,
              'MINER':4,'EXPLODER2':5,'EXPLODER':5}

def parse_level(relpath):
    """Eine Lix-Level-Datei allgemein lesen: Groesse, Figuren-
    zahlen, echte Faehigkeits-Vorraete, Eingange/Ausgaenge und
    alle Tile-Platzierungen (beliebige Tilesets)."""
    info={'size_x':640,'size_y':320,'initial':10,'required':1,
          'spawn_interval':43,'supplies':[0]*6,'hatches':[],
          'goals':[],'placements':[],'german':'','english':''}
    path=os.path.join(ROOT,relpath)
    for line in open(path,encoding='utf-8',errors='replace'):
        line=line.strip()
        m=re.match(r':([^:]+):\s+(-?\d+)\s+(-?\d+)(?:\s+(\S+))?',line)
        if m:
            name,x,y,mod=m.groups()
            x,y,mod=int(x),int(y),mod or ''
            info['placements'].append((name,x,y,mod))
            if name.endswith('.H'):
                # Eingang 32x32: Startpunkt Mitte unten; gedrehter
                # Eingang (r/rrr) schickt die Figuren nach links.
                info['hatches'].append([x+16,y+32,-1 if mod.count('r')%2 else 1])
            elif name.endswith('.G'):
                # Ausgang 64x64: Mitte und Unterkante.
                info['goals'].append([x+32,y+64])
            continue
        m=re.match(r'#(\w+)\s+(-?\d+)',line)
        if m:
            key,val=m.group(1),int(m.group(2))
            if key=='SIZE_X': info['size_x']=val
            elif key=='SIZE_Y': info['size_y']=val
            elif key=='INITIAL': info['initial']=val
            elif key=='REQUIRED': info['required']=val
            elif key=='SPAWN_INTERVAL': info['spawn_interval']=val
            elif key in SKILL_KEYS: info['supplies'][SKILL_KEYS[key]]=val
            continue
        m=re.match(r'\$(GERMAN|ENGLISH)\s+(.*)',line)
        if m:
            info[m.group(1).lower()]=m.group(2)
    assert info['size_x']==640 and info['size_y']<=400, info
    assert info['hatches'] and info['goals'], relpath
    return info

def test_placements():
    """Kompakte Teststrecke aus denselben Construction-Tiles."""
    p=[]
    # Boden aus Ziegelwaenden, Oberkante y=256.
    for x in range(0,640,128):
        p.append(('geoo/construction/wall/big_128x64',x,256,''))
    # Zerstoerbare Saeule als Hindernis (Basher/Miner/Builder/Digger).
    p.append(('geoo/construction/pillar_32',288,224,''))
    p.append(('geoo/construction/pillar_top_shaded',288,208,''))
    # Stahlzaun rechts als nicht zerstoerbare Probe, aber nicht im Weg zum Ziel.
    p.append(('geoo/construction/fence_64x64.S',560,192,''))
    # Eingang und Ausgang zuletzt, damit sie sichtbar oben liegen.
    p.append(('geoo/construction/Hatch.H',80,208,''))
    p.append(('geoo/construction/Goal2.G',496,192,''))
    return p

def mask_rle(mask, height):
    """Bitmaske zeilenweise als Lauflaengen (Startbit fest 0) kodieren."""
    out=bytearray()
    for y in range(height):
        row=mask[y*W:(y+1)*W]; x=0; want=0
        while x<W:
            run=0
            while x<W and row[x]==want and run<255:
                x+=1; run+=1
            out.append(run); want ^= 1
            if x>=W and want==1:
                # Zeile endet mit 1-Lauf: kein weiterer Lauf noetig,
                # der Dekodierer kennt die Zeilenbreite.
                pass
    return bytes(out)

def c_array(name,data,typ='byte'):
    return f"@chunk {typ} {name}[] = {{\n{byte_lines(data)}\n}};\n"

# ---------------------------------------------------------------------------
# Sprites und Symbole
# ---------------------------------------------------------------------------

# Zeilen im Lix-Spriteblatt (Reihenfolge der Aktivitaeten), Auswahl der Bilder.
SPRITES = {
    'Faller':  (1,  [0,2,4]),
    'Splat':   (5,  [0,2,4,6,8]),
    'Exiter':  (8,  [0,2,4,6,8,10]),
    'Walker':  (9,  [0,2,4,6,8,10]),
    'Blocker': (16, [0,2,4,6,8,10,13]),
    'Builder': (17, [0,2,4,6,8,10,12,14]),
    'Basher':  (21, [0,2,4,6,8,10,12,14]),
    'Miner':   (22, [0,2,4,6,8,10,12,14,16,18,20,22]),
    'Digger':  (23, [0,2,4,6,8,10,12,14,16,18]),
}

def sprite_frames():
    sheet=Image.open(os.path.join(ROOT,'data/images/lixsprites.png')).convert('RGB')
    frames={}  # (name,richtung,index) -> (bild,maske)
    allpix=[]
    for name,(row,cols) in SPRITES.items():
        for idx,col in enumerate(cols):
            cell=sheet.crop((1+col*35,1+row*35,35+col*35,35+row*35))
            for direction in ('R','L'):
                im=cell if direction=='R' else cell.transpose(Image.FLIP_LEFT_RIGHT)
                mask=Image.new('L',(34,34),0); rgb=Image.new('RGB',(34,34),(0,0,0))
                for yy in range(34):
                    for xx in range(34):
                        c=im.getpixel((xx,yy))
                        if c!=(0,0,0):
                            mask.putpixel((xx,yy),255); rgb.putpixel((xx,yy),c); allpix.append(c)
                frames[(name,direction,idx)]=(rgb,mask)
    return frames,allpix

def skill_icons():
    sheet=Image.open(os.path.join(ROOT,'data/images/skillsinpanel.png')).convert('RGB')
    # Reihenfolge im Blatt: Walker Runner Climber Floater Imploder Exploder
    # Blocker Builder Platformer Basher Miner Digger ...
    order={'Blocker':6,'Builder':7,'Basher':9,'Miner':10,'Digger':11,'Exploder':5}
    icons={}
    for name,col in order.items():
        cell=sheet.crop((1+col*33,1,33+col*33,33))
        mask=Image.new('L',(32,32),0); rgb=Image.new('RGB',(32,32),(0,0,0))
        for yy in range(32):
            for xx in range(32):
                c=cell.getpixel((xx,yy))
                if c!=(0,0,0):
                    mask.putpixel((xx,yy),255); rgb.putpixel((xx,yy),c)
        icons[name]=(rgb,mask)
    return icons

def quantize_with_palette(img,palette):
    pal_img=Image.new('P',(1,1)); flat=[]
    for c in palette: flat+=list(c)
    flat += [0]*(768-len(flat)); pal_img.putpalette(flat)
    return img.quantize(palette=pal_img,dither=Image.NONE)

# ---------------------------------------------------------------------------
# Programm-Icon (4-Bit mit Maske, wie bei den Schwester-Apps)
# ---------------------------------------------------------------------------

GEOS16=[(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),
        (170,85,0),(170,170,170),(85,85,85),(85,85,255),(85,255,85),
        (85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)]

def nearest16(c):
    return min(range(16),key=lambda i:sum((c[k]-GEOS16[i][k])**2 for k in range(3)))

def icon_moniker(name,size_name,w,h,walker):
    # Figur gross auf Ziegelboden, durchsichtiger Hintergrund.
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    scale=max(1,min(w//20,h//24))
    fig=walker.resize((34*scale,34*scale),Image.NEAREST)
    img.alpha_composite(fig,((w-fig.width)//2,h-fig.height- max(2,h//10)))
    for x in range(2,w-2):
        for y in range(h-max(3,h//10),h-1):
            img.putpixel((x,y),(170,85,0,255) if (x//8+y//3)%2 else (255,85,85,255))
    data=bytearray()
    for y in range(h):
        # Maskenzeile
        for x in range(0,w,8):
            v=0
            for k in range(8):
                if x+k<w and img.getpixel((x+k,y))[3]: v|=0x80>>k
            data.append(v)
        # 4-Bit-Farbzeile, zwei Punkte je Byte
        for x in range(0,w,2):
            a=nearest16(img.getpixel((x,y))[:3])
            b=nearest16(img.getpixel((x+1,y))[:3]) if x+1<w else 0
            data.append((a<<4)|b)
    return f"""@visMoniker {name} = {{
    size = {size_name};
    style = icon;
    aspectRatio = normal;
    color = color4;
    cachedSize = {w}, {h};
    gstring {{
        GSDrawBitmapAtCP({len(data)+6}),
        Bitmap({w}, {h}, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),
{byte_lines(bytes(data),chr(9))}
        GSEndString()
    }}
}}
"""

# Level-Reihenfolge in GeoLemminge: vier Tutorials plus
# Teststrecke. Treppenbauer behaelt seine Testvorraete aus
# 0.1-0.3, die neuen Tutorials ihre echten Vorraete aus den
# Level-Dateien, die Teststrecke bekommt zusaetzlich
# Explodierer zum Ausprobieren.
LEVEL_FILES = [
    ('levels/tutorial/basic/builders.txt', [3,15,3,3,3,0]),
    ('levels/tutorial/basic/bashers.txt', None),
    ('levels/tutorial/basic/diggers.txt', None),
    ('levels/tutorial/basic/miners.txt', None),
    (None, [3,5,3,3,3,3]),   # Teststrecke, kein Originallevel
]

def main():
    os.makedirs(OUT,exist_ok=True); os.makedirs(PREVIEW,exist_ok=True)
    levels=[]; infos=[]
    for idx,(relpath,supplies) in enumerate(LEVEL_FILES):
        if relpath:
            info=parse_level(relpath)
            if supplies: info['supplies']=supplies
            placements=info['placements']
        else:
            info={'size_y':320,'initial':5,'required':3,
                  'spawn_interval':30,'supplies':supplies,
                  'hatches':[[96,240,1]],'goals':[[528,256]],
                  'german':'Teststrecke','english':'Test track'}
            placements=test_placements()
        canvas,solid,steel=compose(placements, info['size_y'])
        canvas.save(os.path.join(PREVIEW,f'level{idx}.png'))
        levels.append((canvas,solid,steel)); infos.append(info)
    # Gemeinsame Palette aus allen Leveln, damit Farben stabil bleiben.
    total_h=sum(infos[i]['size_y'] for i in range(len(levels)))
    both=Image.new('RGB',(W,total_h)); y=0
    for canvas,_,_ in levels:
        both.paste(canvas,(0,y)); y+=canvas.height
    _,palette=quantize(both,16)
    meta={'palette':palette,'levels':[]}
    for idx,(canvas,solid,steel) in enumerate(levels):
        height=infos[idx]['size_y']
        q=quantize_with_palette(canvas,palette)
        # Ein Streifen (640 x 80) je Ressource, damit keine
        # Ressource zu gross wird; Hoehen bis 400 = 5 Streifen.
        for strip in range((height+79)//80):
            part=q.crop((0,strip*80,W,min(height,(strip+1)*80)))
            text,size=bitmap_chunk(f'BmpLevel{idx}Strip{strip}',part,palette,fourbit=True)
            with open(os.path.join(OUT,f'glevel{idx}{chr(97+strip)}.goh'),'w') as f:
                f.write('/* Erzeugt von tools/convert_lix.py aus CC0-Lix-Tiles. Nicht von Hand aendern. */\n')
                f.write(text)
        meta['levels'].append({'german':infos[idx]['german'],
            'english':infos[idx]['english'],'height':height,
            'initial':infos[idx]['initial'],'required':infos[idx]['required'],
            'spawn_interval':infos[idx]['spawn_interval'],
            'supplies':infos[idx]['supplies'],
            'hatches':infos[idx]['hatches'],'goals':infos[idx]['goals'],
            'solid':sum(solid),'steel':sum(steel),
            'solid_rle':len(mask_rle(solid,height)),
            'steel_rle':len(mask_rle(steel,height))})
    # Masken als RLE in eine eigene Datei (Logik + Host-Test nutzen sie).
    with open(os.path.join(OUT,'glevelmask.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py: Kollisionsmasken (RLE je Zeile). */\n')
        for idx,(canvas,solid,steel) in enumerate(levels):
            height=infos[idx]['size_y']
            f.write(c_array(f'level{idx}SolidRle',mask_rle(solid,height)))
            f.write(c_array(f'level{idx}SteelRle',mask_rle(steel,height)))
    # Host-Test braucht dieselben Masken ohne @chunk.
    host=os.path.join(os.path.dirname(OUT),'test','glevelmask-host.h')
    with open(host,'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py: Masken fuer den Host-Test. */\n')
        for idx,(canvas,solid,steel) in enumerate(levels):
            height=infos[idx]['size_y']
            for name,mask in ((f'level{idx}SolidRle',solid),
                              (f'level{idx}SteelRle',steel)):
                data=mask_rle(mask,height)
                f.write(f'static const unsigned char {name}[{len(data)}] = {{\n')
                f.write(byte_lines(data)); f.write('};\n')
    # Sprites: eigene Palette aus allen Figurenpunkten.
    frames,allpix=sprite_frames(); icons=skill_icons()
    sample=Image.new('RGB',(len(allpix),1)); sample.putdata(allpix)
    _,spalette=quantize(sample,16)
    meta['sprite_palette']=spalette; meta['sprites']={}
    chunks=[]; table=[]
    for name,(row,cols) in SPRITES.items():
        meta['sprites'][name]=len(cols)
        for direction in ('R','L'):
            entries=[]
            for idx in range(len(cols)):
                rgb,mask=frames[(name,direction,idx)]
                q=quantize_with_palette(rgb,spalette)
                cname=f'Bmp{name}{direction}{idx}'
                text,size=bitmap_chunk(cname,q,spalette,mask,fourbit=True)
                chunks.append(text); entries.append('@'+cname)
            table.append(f"static const optr sprite{name}{direction}[{len(cols)}] = {{ {', '.join(entries)} }};")
    for name,(rgb,mask) in icons.items():
        q=quantize_with_palette(rgb,spalette)
        text,size=bitmap_chunk(f'BmpSkill{name}',q,spalette,mask,fourbit=True)
        chunks.append(text)
    with open(os.path.join(OUT,'gsprites.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py aus CC0-Lix-Sprites. Nicht von Hand aendern. */\n')
        f.write('\n'.join(chunks))
    with open(os.path.join(OUT,'gspritetab.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py: Sprite-Tabellen. */\n')
        f.write('\n'.join(table)); f.write('\n')
    # Icon aus dem Walker-Bild.
    walker,_=frames[('Walker','R',0)]
    # Transparenz fuer das Icon wiederherstellen.
    sheet=Image.open(os.path.join(ROOT,'data/images/lixsprites.png')).convert('RGBA')
    cell=sheet.crop((1,1+9*35,35,35+9*35))
    for yy in range(34):
        for xx in range(34):
            if cell.getpixel((xx,yy))[:3]==(0,0,0): cell.putpixel((xx,yy),(0,0,0,0))
    with open(os.path.join(OUT,'gicon.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py aus dem CC0-Lix-Walker. */\n')
        f.write(icon_moniker('GLargeIconMoniker','large',64,40,cell))
        f.write(icon_moniker('GSmallIconMoniker','standard',48,30,cell))
        f.write(icon_moniker('GTinyIconMoniker','tiny',32,20,cell))
        f.write(icon_moniker('GMiniIconMoniker','tiny',15,15,cell))
    with open(os.path.join(OUT,'gdata-meta.json'),'w') as f:
        json.dump(meta,f,indent=1)
    print(json.dumps(meta,indent=1))

if __name__=='__main__':
    main()
