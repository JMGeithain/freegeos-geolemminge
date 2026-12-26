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
W, H = 640, 400  # Maximalmasse; jedes Level hat eigene Breite/Hoehe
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

_tile_cache = {}
def load_tile(name):
    if name in _tile_cache:
        return _tile_cache[name].copy()
    im = Image.open(os.path.join(ROOT,'images',name+'.png')).convert('RGBA')
    # Gadgets sind Animationsstreifen mit 1 Pixel Rand/Trennung.
    if name.endswith('.H'):
        im = im.crop((1,1,33,33))
    elif name.endswith('.G'):
        im = im.crop((1,1,65,65))
    elif name.endswith('.T'):
        im = im.crop((1,1,34,33))
    _tile_cache[name] = im
    return im.copy()

def transformed(im, mod):
    # Reihenfolge wie im Lix-Format: erst vertikal spiegeln
    # (f), dann im Uhrzeigersinn drehen (je r eine Vierteldrehung).
    if 'f' in mod:
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    for _ in range(mod.count('r')):
        im = im.transpose(Image.ROTATE_270)
    return im

def compose(placements, width, height, torus_x=0, torus_y=0,
            background=(0,0,0)):
    """Tiles in Levelbild plus Kollisionsmasken zusammensetzen.

    Modifikatoren der Level-Dateien: f = vertikal spiegeln,
    r/rr/rrr = drehen, d = dunkel (loescht vorhandenes
    Gelaende und wird abgedunkelt gezeichnet, ohne Kollision),
    n = no-overwrite (nur in noch leere Punkte malen).
    Gadgets (.H Eingang, .G Ausgang, .T/.W/.F Gefahren) und
    Stahl (.S) werden an der Endung erkannt; das gilt fuer
    alle Tilesets (geoo, matt, simon, amanda). In Torus-
    Leveln laufen Tiles ueber die Naht weiter statt
    abgeschnitten zu werden.
    """
    canvas = Image.new('RGB',(width,height),background)
    solid = bytearray(width*height); steel = bytearray(width*height)
    painted = bytearray(width*height)
    for name,x,y,mod in placements:
        im = transformed(load_tile(name), mod)
        gadget = name.endswith(('.H','.G','.T','.W','.F'))
        is_steel = name.endswith('.S')
        dark = 'd' in mod
        no_over = 'n' in mod
        px = im.load()
        for yy in range(im.height):
            for xx in range(im.width):
                r,g,b,a = px[xx,yy]; X,Y=x+xx,y+yy
                if torus_x: X %= width
                if torus_y: Y %= height
                if not (0<=X<width and 0<=Y<height): continue
                if (r,g,b)==MAGENTA or a<128: continue
                i = Y*width+X
                if no_over and painted[i]: continue
                if dark:
                    # Dunkles Tile: Gelaende an dieser Stelle
                    # entfernen, Bild abgedunkelt zeigen.
                    canvas.putpixel((X,Y),(r//2,g//2,b//2))
                    solid[i]=0; steel[i]=0; painted[i]=1
                    continue
                canvas.putpixel((X,Y),(r,g,b))
                painted[i]=1
                if not gadget:
                    solid[i]=1
                    # Ein spaeteres normales Tile ueber Stahl macht die
                    # Stelle wieder zerstoerbar (Reihenfolge zaehlt).
                    steel[i]=1 if is_steel else 0
    return canvas,solid,steel

SKILL_KEYS = {'BLOCKER':0,'BUILDER':1,'BASHER':2,'DIGGER':3,
              'MINER':4,'EXPLODER2':5,'EXPLODER':5}

OTHER_SKILLS = {'CLIMBER','FLOATER','WALKER','JUMPER','RUNNER',
    'PLATFORMER','BATTER','CUBER','STUNNER','BURNER'}

def expand_groups(placements, groups, depth=0):
    """Tile-Gruppen in Einzel-Tiles aufloesen.

    Eine Gruppe wird wie ein einzelnes Tile gespiegelt/gedreht:
    Erst die ganze Gruppe als Bild denken (Begrenzungsrechteck
    aus den Tile-Groessen), dann jeden Tile-Punkt in diesem
    Rechteck transformieren und den Modifikator des Tiles mit
    dem der Gruppe verketten (f vor r, wie im Format).
    """
    assert depth < 8, 'Tile-Gruppen zu tief verschachtelt'
    out=[]
    for name,x,y,mod in placements:
        if not name.startswith('Group-'):
            out.append((name,x,y,mod)); continue
        members = expand_groups(groups[name[6:]], groups, depth+1)
        # Begrenzungsrechteck der Gruppe in untransformierter Lage.
        boxes=[]
        for mname,mx,my,mmod in members:
            im = transformed(load_tile(mname), mmod)
            boxes.append((mx,my,im.width,im.height))
        gx0=min(b[0] for b in boxes); gy0=min(b[1] for b in boxes)
        gx1=max(b[0]+b[2] for b in boxes); gy1=max(b[1]+b[3] for b in boxes)
        gw,gh = gx1-gx0, gy1-gy0
        for (mname,mx,my,mmod),(bx,by,bw,bh) in zip(members,boxes):
            # Tile-Rechteck relativ zur Gruppe transformieren:
            # f spiegelt vertikal, je r eine Vierteldrehung im
            # Uhrzeigersinn (Punkt (u,v) -> (H-1-v, u)).
            rx,ry,rw,rh = bx-gx0, by-gy0, bw, bh
            cw,ch = gw,gh
            if 'f' in mod:
                ry = ch - ry - rh
            for _ in range(mod.count('r')):
                rx,ry,rw,rh = ch - ry - rh, rx, rh, rw
                cw,ch = ch,cw
            # Modifikatoren verketten: d/n der Gruppe gelten fuer
            # alle Mitglieder, f/r addieren sich.
            newmod = mmod.replace('d','').replace('n','')
            if 'd' in mod or 'd' in mmod: newmod += 'd'
            if 'n' in mod or 'n' in mmod: newmod += 'n'
            # Dreh-/Spiegelanteile korrekt verketten: Erst wirkt
            # der Tile-Modifikator, dann der der Gruppe. Die
            # Verkettung ist wieder eine der acht Lagen
            # (Drehung, ggf. mit Spiegelung); wir finden sie
            # ueber zwei Probepunkte statt Buchstaben zu addieren,
            # weil Spiegeln und Drehen nicht vertauschen.
            def lage(m, u, v):
                if 'f' in m: v = -v
                for _ in range(m.count('r')):
                    u, v = -v, u
                return (u, v)
            ziel = [lage(mod, *lage(newmod, u, v))
                    for u, v in ((1, 0), (0, 1))]
            for kandidat in ('', 'r', 'rr', 'rrr',
                             'f', 'fr', 'frr', 'frrr'):
                if [lage(kandidat, u, v) for u, v in ((1, 0), (0, 1))] == ziel:
                    newmod = kandidat + ''.join(
                        c for c in newmod if c in 'dn')
                    break
            out.append((mname, x+rx, y+ry, newmod))
    return out

def parse_level(relpath):
    """Eine Lix-Level-Datei allgemein lesen: Groesse, Torus,
    Hintergrund, Figurenzahlen, echte Faehigkeits-Vorraete,
    Eingaenge/Ausgaenge und alle Tile-Platzierungen
    (beliebige Tilesets, Tile-Gruppen aufgeloest).

    Level, die eine nicht vorhandene Mechanik brauchen
    (andere Faehigkeiten als die sechs der Leiste, Gefahren
    .T/.W/.F ausser der Deko-Steamfalle der Treppenbauer),
    fallen hier mit Assertion heraus statt halb eingebaut
    zu werden.
    """
    info={'size_x':640,'size_y':320,'torus_x':0,'torus_y':0,
          'background':[0,0,0],'initial':10,'required':1,
          'spawn_interval':43,'supplies':[0]*6,'hatches':[],
          'goals':[],'placements':[],'german':'','english':'',
          'author':'','other_skills':{},'hazards':[]}
    groups={}; current=None
    path=os.path.join(ROOT,relpath)
    for line in open(path,encoding='utf-8',errors='replace'):
        line=line.strip()
        m=re.match(r'\$BEGIN_TILE_GROUP\s+(\S+)',line)
        if m:
            current=m.group(1); groups[current]=[]; continue
        if line.startswith('$END_TILE_GROUP'):
            current=None; continue
        m=re.match(r':([^:]+):\s+(-?\d+)\s+(-?\d+)(?:\s+(\S+))?',line)
        if m:
            name,x,y,mod=m.groups()
            x,y,mod=int(x),int(y),mod or ''
            if current is not None:
                groups[current].append((name,x,y,mod)); continue
            info['placements'].append((name,x,y,mod))
            if name.endswith('.H'):
                # Eingang 32x32: Startpunkt Mitte unten; Modifier
                # r schickt die Figuren nach links.
                info['hatches'].append([x+16,y+32,-1 if 'r' in mod else 1])
            elif name.endswith('.G'):
                # Ausgang 64x64: Mitte und Unterkante.
                info['goals'].append([x+32,y+64])
            elif name.endswith(('.T','.W','.F')):
                info['hazards'].append(name)
            continue
        m=re.match(r'#(\w+)\s+(-?\d+)',line)
        if m:
            key,val=m.group(1),int(m.group(2))
            if key=='SIZE_X': info['size_x']=val
            elif key=='SIZE_Y': info['size_y']=val
            elif key=='TORUS_X': info['torus_x']=val
            elif key=='TORUS_Y': info['torus_y']=val
            elif key=='BACKGROUND_RED': info['background'][0]=val
            elif key=='BACKGROUND_GREEN': info['background'][1]=val
            elif key=='BACKGROUND_BLUE': info['background'][2]=val
            elif key=='INITIAL': info['initial']=val
            elif key=='REQUIRED': info['required']=val
            elif key=='SPAWN_INTERVAL': info['spawn_interval']=val
            elif key in SKILL_KEYS:
                # EXPLODER ist in Lix der Implodierer, EXPLODER2
                # der Explodierer mit Rueckstoss; GeoLemminge
                # kennt nur den Selbstmord-Lemming. Level mit
                # Implodierer-Vorrat wuerden falsch spielen.
                assert key != 'EXPLODER' or val <= 0, (relpath,key,val)
                info['supplies'][SKILL_KEYS[key]]=val
            elif key in OTHER_SKILLS and val != 0:
                info['other_skills'][key]=val
            continue
        m=re.match(r'\$(GERMAN|ENGLISH|AUTHOR)\s+(.*)',line)
        if m:
            info[m.group(1).lower()]=m.group(2)
    info['placements'] = expand_groups(info['placements'], groups)
    assert 0 < info['size_x'] <= 640 and 0 < info['size_y'] <= 400, info
    assert info['hatches'] and info['goals'], relpath
    assert not info['other_skills'], (relpath, info['other_skills'])
    # -1 heisst in Lix unendlicher Vorrat (Minefield: Blocker
    # und Explodierer). GeoLemminge zeigt dafuer 99 - mehr als
    # Figuren im Level, also praktisch unendlich, ohne dass
    # Leiste und Logik einen Sonderfall brauchen.
    info['supplies'] = [99 if v < 0 else v for v in info['supplies']]
    info['background'] = tuple(info['background'])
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

def mask_rle(mask, width, height):
    """Bitmaske zeilenweise als Lauflaengen (Startbit fest 0) kodieren."""
    out=bytearray()
    for y in range(height):
        row=mask[y*width:(y+1)*width]; x=0; want=0
        while x<width:
            run=0
            while x<width and row[x]==want and run<255:
                x+=1; run+=1
            out.append(run); want ^= 1
            if x>=width and want==1:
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

# Das Mini-Icon (15x15) muss style=tool tragen, sonst
# findet das Express-Menue es nicht und zeigt ein
# generisches Symbol (Johannes, 26.12.2026). Alle
# Schwester-Apps deklarieren ihr Mini-Icon so.
def icon_moniker(name,size_name,w,h,walker,style='icon'):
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
    style = {style};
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

# Level-Reihenfolge in GeoLemminge 0.5: vier Tutorials,
# sechzehn echte Einzelspieler-Level, Teststrecke.
# Die sechzehn sind alle Level aus den Lix-Daten, die zur
# vorhandenen Mechanik passen (Blocker, Treppenbauer,
# Basher, Graeber, Miner, Sprengen; keine Gefahren;
# hoechstens 640 x 400; hoechstens 80 Figuren). Nicht dabei:
# "Downward Reduction Solitaire" (150 Figuren) und die
# doppelte Minefield-Fassung unter misc/contests.
# Treppenbauer behaelt seine Testvorraete aus 0.1-0.4, alle
# anderen ihre echten Vorraete aus den Level-Dateien, die
# Teststrecke zusaetzlich Explodierer zum Ausprobieren.
# Anzeigename: Tutorials deutsch wie bisher, die echten
# Level mit ihrem Originaltitel ($ENGLISH) wie in Lix.
LEVEL_FILES = [
    ('levels/tutorial/basic/builders.txt', [3,15,3,3,3,0],
     'Treppenbauer (Tutorial)'),
    ('levels/tutorial/basic/bashers.txt', None,
     'Horizontalbohrer (Tutorial)'),
    ('levels/tutorial/basic/diggers.txt', None,
     'Vertikalgräber (Tutorial)'),
    ('levels/tutorial/basic/miners.txt', None,
     'Hacker (Tutorial)'),
    ('levels/single/clam/Humane/about-face.txt', None, None),
    ('levels/single/clam/Outtakes/tribute-to-sliding.txt', None, None),
    ('levels/single/nepster/Planet/08_MinimalisticPlatforms.txt', None, None),
    ('levels/single/misc/miniatures/scrapingthescripture.txt', None, None),
    ('levels/single/misc/miniatures/solitaryconfinement.txt', None, None),
    ('levels/single/lemforum/Daunting/backslash.txt', None, None),
    ('levels/single/geoo/wrappy/3lix1miner.txt', None, None),
    ('levels/single/geoo/wrappy/justmine.txt', None, None),
    ('levels/single/geoo/wrappy/welcometospace.txt', None, None),
    ('levels/single/misc/contests/misaligned.txt', None, None),
    ('levels/single/rubix/Pleasant/overexposure.txt', None, None),
    ('levels/single/rubix/Perplexing/theicebox.txt', None, None),
    ('levels/single/nepster/Planet/19_UglyBricks.txt', None, None),
    ('levels/single/lemforum/Vicious/heedthetrafficlight.txt', None, None),
    ('levels/single/clam/Arcane/box-of-tricks.txt', None, None),
    ('levels/single/geoo/sketchy/minefield.txt', None, None),
    (None, [3,5,3,3,3,3], 'Teststrecke'),  # kein Originallevel
]

def geos_text(s):
    """Text fuer GEOS-C-Strings: Umlaute als Oktalwerte."""
    return (s.replace('ä', r'\212').replace('ö', r'\232')
             .replace('ü', r'\237').replace('ß', r'\247')
             .replace('Ä', r'\200').replace('Ö', r'\205')
             .replace('Ü', r'\206').replace('"', r'\"'))

def c_row(values, width):
    vals = list(values) + [0] * (width - len(values))
    return '{ ' + ', '.join(str(v) for v in vals) + ' }'

def write_level_tables(infos):
    """Logik-Tabellen, UI-Namen, Ressourcen-Bloecke und die
    Ressourcenliste fuer die .gp-Datei erzeugen. So stehen
    Leveldaten nur an einer Stelle (den Level-Dateien) und
    koennen nicht zwischen Konverter, Logik und Oberflaeche
    auseinanderlaufen."""
    n = len(infos)
    maxhatch = max(len(i['hatches']) for i in infos)
    maxgoal = max(len(i['goals']) for i in infos)
    with open(os.path.join(OUT,'glevels.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py aus den\n'
                ' * CC0-Level-Dateien. Nicht von Hand aendern. */\n')
        f.write(f'#define GL_NLEVEL   {n}\n')
        f.write(f'#define GL_MAXHATCH {maxhatch}\n')
        f.write(f'#define GL_MAXGOAL  {maxgoal}\n')
        def table(name, typ, rows):
            f.write(f'static const {typ} {name}[GL_NLEVEL]'
                    f'[{len(rows[0])}] = {{\n')
            for r in rows:
                f.write('    ' + c_row(r, len(rows[0])) + ',\n')
            f.write('};\n')
        def column(name, typ, vals):
            f.write(f'static const {typ} {name}[GL_NLEVEL] = {{ '
                    + ', '.join(str(v) for v in vals) + ' };\n')
        column('glLevelW','short',[i['size_x'] for i in infos])
        column('glLevelH','short',[i['size_y'] for i in infos])
        column('glTorusX','unsigned char',[i['torus_x'] for i in infos])
        column('glTorusY','unsigned char',[i['torus_y'] for i in infos])
        table('glBg','unsigned char',[list(i['background']) for i in infos])
        column('glNHatch','short',[len(i['hatches']) for i in infos])
        table('glHatchX','short',
              [[h[0] for h in i['hatches']] + [0]*(maxhatch-len(i['hatches']))
               for i in infos])
        table('glHatchY','short',
              [[h[1] for h in i['hatches']] + [0]*(maxhatch-len(i['hatches']))
               for i in infos])
        table('glHatchDir','signed char',
              [[h[2] for h in i['hatches']] + [0]*(maxhatch-len(i['hatches']))
               for i in infos])
        column('glNGoal','short',[len(i['goals']) for i in infos])
        table('glGoalX','short',
              [[g[0] for g in i['goals']] + [0]*(maxgoal-len(i['goals']))
               for i in infos])
        table('glGoalBottom','short',
              [[g[1] for g in i['goals']] + [0]*(maxgoal-len(i['goals']))
               for i in infos])
        column('glInitial','short',[i['initial'] for i in infos])
        column('glRequired','short',[i['required'] for i in infos])
        column('glSpawnInt','short',[i['spawn_interval'] for i in infos])
        table('glSupplies','short',[i['supplies'] for i in infos])
    with open(os.path.join(OUT,'glevelnames.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py: Levelnamen\n'
                ' * fuer Statuszeile und Levelauswahl. */\n')
        for idx,info in enumerate(infos):
            f.write(f'@chunk char StrLevel{idx}[] = '
                    f'"{geos_text(info["display"])}";\n')
        # Die optr-Tabelle dazu steht in glevelres.goh, weil
        # sie kein lmem-Chunk ist, sondern Code-Daten.
    with open(os.path.join(OUT,'glevelres.goh'),'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py: Levelbilder\n'
                ' * und Masken, je Streifen/Level eine eigene\n'
                ' * discardable Ressource, damit bei 21 Leveln\n'
                ' * nur das aktuelle Level im Speicher stehen muss\n'
                ' * (sonst KR-16 Speicher voll). */\n')
        for idx,info in enumerate(infos):
            for strip in range((info['size_y']+79)//80):
                f.write(f'@start LevelBmp{idx}{chr(65+strip)}, data;\n')
                f.write(f'@include "glevel{idx}{chr(97+strip)}.goh"\n')
                f.write(f'@end LevelBmp{idx}{chr(65+strip)};\n')
            f.write(f'@start MaskRes{idx}, data;\n')
            f.write(f'@include "gmask{idx}.goh"\n')
            f.write(f'@end MaskRes{idx};\n')
        f.write('static const optr levelStrips[GL_NLEVEL][5] = {\n')
        for idx,info in enumerate(infos):
            strips = [f'@BmpLevel{idx}Strip{s}'
                      for s in range((info['size_y']+79)//80)]
            strips += [strips[0]] * (5 - len(strips))
            f.write('    { ' + ', '.join(strips) + ' },\n')
        f.write('};\n')
        f.write('static const optr levelMasks[GL_NLEVEL][2] = {\n')
        for idx in range(n):
            f.write(f'    {{ @level{idx}SolidRle, @level{idx}SteelRle }},\n')
        f.write('};\n')
        f.write('static const optr levelNames[GL_NLEVEL] = {\n')
        for idx in range(n):
            f.write(f'    @StrLevel{idx},\n')
        f.write('};\n')
    # Ressourcenliste in glemming.gp zwischen den Markern ersetzen.
    gp_path = os.path.join(OUT,'glemming.gp')
    gp = open(gp_path).read()
    lines = []
    for idx,info in enumerate(infos):
        for strip in range((info['size_y']+79)//80):
            lines.append(f'resource LevelBmp{idx}{chr(65+strip)}'
                         '   lmem read-only shared discardable')
        lines.append(f'resource MaskRes{idx}'
                     '      lmem read-only shared discardable')
    gp = re.sub(r'(# BEGIN Levelressourcen[^\n]*\n).*?(# END Levelressourcen)',
                lambda m: m.group(1) + '\n'.join(lines) + '\n' + m.group(2),
                gp, flags=re.S)
    open(gp_path,'w').write(gp)

def main():
    os.makedirs(OUT,exist_ok=True); os.makedirs(PREVIEW,exist_ok=True)
    levels=[]; infos=[]
    for idx,(relpath,supplies,display) in enumerate(LEVEL_FILES):
        if relpath:
            info=parse_level(relpath)
            if supplies: info['supplies']=supplies
            placements=info['placements']
            # Die Steamfalle der Treppenbauer ist Dekoration;
            # echte Gefahren wuerden eine Mechanik brauchen,
            # die es nicht gibt - solche Level nicht einbauen.
            assert all(h.endswith('steam_up.T') for h in info['hazards']), \
                (relpath, info['hazards'])
        else:
            info={'size_x':640,'size_y':320,'torus_x':0,'torus_y':0,
                  'background':(0,0,0),'initial':5,'required':3,
                  'spawn_interval':30,'supplies':supplies,
                  'hatches':[[96,240,1]],'goals':[[528,256]],
                  'german':'Teststrecke','english':'Test track',
                  'author':''}
            placements=test_placements()
        info['display'] = display or info['english']
        info['source'] = relpath or ''
        canvas,solid,steel=compose(placements, info['size_x'],
            info['size_y'], info['torus_x'], info['torus_y'],
            info['background'])
        canvas.save(os.path.join(PREVIEW,f'level{idx}.png'))
        levels.append((canvas,solid,steel)); infos.append(info)
    meta={'levels':[]}
    for idx,(canvas,solid,steel) in enumerate(levels):
        info=infos[idx]; width=info['size_x']; height=info['size_y']
        # Eigene 16-Farben-Palette je Level: Bei 21 Leveln
        # wuerde eine gemeinsame Palette die Farben der
        # einzelnen Level zu stark vermischen.
        _,palette=quantize(canvas,16)
        q=quantize_with_palette(canvas,palette)
        # Ein Streifen (Breite x 80) je Ressource, damit keine
        # Ressource zu gross wird; Hoehen bis 400 = 5 Streifen.
        strip_bytes=0
        for strip in range((height+79)//80):
            part=q.crop((0,strip*80,width,min(height,(strip+1)*80)))
            text,size=bitmap_chunk(f'BmpLevel{idx}Strip{strip}',part,palette,fourbit=True)
            strip_bytes += size
            with open(os.path.join(OUT,f'glevel{idx}{chr(97+strip)}.goh'),'w') as f:
                f.write('/* Erzeugt von tools/convert_lix.py aus CC0-Lix-Tiles. Nicht von Hand aendern. */\n')
                f.write(text)
        # Masken je Level in eine eigene Datei/Ressource.
        with open(os.path.join(OUT,f'gmask{idx}.goh'),'w') as f:
            f.write('/* Erzeugt von tools/convert_lix.py: Kollisionsmasken (RLE je Zeile). */\n')
            f.write(c_array(f'level{idx}SolidRle',mask_rle(solid,width,height)))
            f.write(c_array(f'level{idx}SteelRle',mask_rle(steel,width,height)))
        meta['levels'].append({'display':info['display'],
            'german':info['german'],'english':info['english'],
            'author':info['author'],'source':info['source'],
            'width':width,'height':height,
            'torus_x':info['torus_x'],'torus_y':info['torus_y'],
            'background':list(info['background']),
            'initial':info['initial'],'required':info['required'],
            'spawn_interval':info['spawn_interval'],
            'supplies':info['supplies'],
            'hatches':info['hatches'],'goals':info['goals'],
            'solid':sum(solid),'steel':sum(steel),
            'solid_rle':len(mask_rle(solid,width,height)),
            'steel_rle':len(mask_rle(steel,width,height)),
            'strip_bytes':strip_bytes})
    # Host-Test braucht dieselben Masken ohne @chunk, plus die
    # erwarteten Levelwerte als Tabellen.
    host=os.path.join(os.path.dirname(OUT),'test','glevelmask-host.h')
    with open(host,'w') as f:
        f.write('/* Erzeugt von tools/convert_lix.py: Masken fuer den Host-Test. */\n')
        for idx,(canvas,solid,steel) in enumerate(levels):
            info=infos[idx]
            for name,mask in ((f'level{idx}SolidRle',solid),
                              (f'level{idx}SteelRle',steel)):
                data=mask_rle(mask,info['size_x'],info['size_y'])
                f.write(f'static const unsigned char {name}[{len(data)}] = {{\n')
                f.write(byte_lines(data)); f.write('};\n')
        f.write('static const unsigned char *hostMasks[GL_NLEVEL][2] = {\n')
        for idx in range(len(levels)):
            f.write(f'    {{ level{idx}SolidRle, level{idx}SteelRle }},\n')
        f.write('};\n')
        for name,key in (('hostSolidCount','solid'),
                         ('hostSteelCount','steel')):
            f.write(f'static const int {name}[GL_NLEVEL] = {{ '
                    + ', '.join(str(m[key]) for m in meta['levels'])
                    + ' };\n')
    write_level_tables(infos)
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
        f.write(icon_moniker('GMiniIconMoniker','tiny',15,15,cell,'tool'))
    with open(os.path.join(OUT,'gdata-meta.json'),'w') as f:
        json.dump(meta,f,indent=1)
    print(json.dumps(meta,indent=1))

if __name__=='__main__':
    main()
