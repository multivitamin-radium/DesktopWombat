"""Offline artwork renderer. Requires Pillow, resvg-py and Microsoft YaHei UI."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parents[1] / 'app'
sys.path.insert(0, str(HERE))
import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from animation import art, resting, COUNTS, W, H, FPS
import layout


PREVIEW = HERE.parent / 'docs' / 'images'
import resvg_py
OUT=HERE/'sprites'

def render(svg, size):
    data=resvg_py.svg_to_bytes(svg_string=svg,zoom=3,skip_system_fonts=True)
    return Image.open(io.BytesIO(data)).convert('RGBA').resize(size,Image.Resampling.LANCZOS)

def illustration(svg,size):
    # Grow a soft cream rim at 3x, then downsample in premultiplied alpha.
    large=render(svg,(size[0]*3,size[1]*3))
    rim=large.getchannel('A').filter(ImageFilter.MaxFilter(5))
    back=Image.new('RGBA',large.size,'#fff7e7')
    back.putalpha(rim)
    back.alpha_composite(large)
    return back.resize(size,Image.Resampling.LANCZOS)

def check_contact(im):
    # Native 180x134 sprites. The dark nails end above the brown sole outline.
    grey=im.convert('L')
    for x,y in ((55,118),(85,119),(113,118),(139,119)):
        sole=[grey.getpixel((u,y)) for u in range(x-3,x+4)]
        if min(sole)<42 or max(sole)>132:
            raise ValueError(f'Check sole contact at {x},{y}')
        if grey.crop((x-18,y-5,x-5,y)).getextrema()[0]>=42:
            raise ValueError(f'No visible nails above {x},{y}')


def sprite_pose(pose):
    n=COUNTS[pose]
    for i in range(n):
        t=i/(n if pose=='idle' else n-1)
        im=illustration(art(pose,t),layout.SPRITE)
        if pose in ('idle','rub'):
            check_contact(im)
        im.save(OUT/f'{pose}{i:02d}.png')
    print(pose,n,flush=True)

def static_assets():
    OUT.mkdir(exist_ok=True)
    (PREVIEW/'wombat-original.svg').write_text(art('idle',0),encoding='utf8')
    rest=illustration(resting(),(layout.TW,layout.TH))
    rest.save(OUT/'rest.png')
    rest.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(OUT/'rest_left.png')
    a=illustration(resting(),(204,279))
    sheet=Image.new('RGB',(500,322),'#232433')
    sheet.paste(a,(296,21),a)
    a=a.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sheet.paste(a,(0,21),a)
    sheet.save(PREVIEW/'rest-preview.png')
    poses=[('idle',0),('scratch',.32),('rub',.34),('nuzzle',.44),('hop',.48),('doze',.55)]
    sheet=Image.new('RGB',(3*W,2*H),'#fff6e6')
    for i,(name,t) in enumerate(poses):
        a=illustration(art(name,t),(W,H))
        sheet.paste(a,(W*(i%3),H*(i//3)),a)
    sheet.save(PREVIEW/'poses.png')

ICONS={
 'call':'<path fill="#402e31" stroke="none" d="M4 2 Q2 2 2 6 Q3 18 17 22 Q21 22 22 18 L22 16 Q22 15 16 12.8 Q15 12 13 15 Q9 13 8 10 Q11 8 10 7 L7 2Z"/>',
 'dot':'<path fill="#ffca64" d="M3 12 C3 0 22 0 22 12 Q21 21 11 20 L5 22 L6 18 Q3 16 3 12Z"/><path d="M9 11v1m6 -1v1"/>',
 'settings':'<path d="M3 6h4m5 0h9M3 12h10m5 0h3M3 18h4m5 0h9"/><g fill="#fa9571"><circle cx="9" cy="6" r="2.3"/><circle cx="15" cy="12" r="2.3"/><circle cx="9" cy="18" r="2.3"/></g>',
 'calendar':'<rect x="3" y="5" width="18" height="16" rx="4" fill="#b4d8ba"/><path d="M7 3v4m10 -4v4M3 10h18M8 15h2m4 0h2"/>',
 'scheduled':'<circle cx="12" cy="13" r="9" fill="#ffcd6e"/><path d="M12 8v5l3 2M3 5l3 -3m12 0l3 3"/>',
 'gmail':'<rect x="2" y="5" width="20" height="15" rx="4" fill="#ff9b7e"/><path d="M3 7l9 7 9 -7"/>'
}

def button(spec,locale,hover):
    key,_,_,w,h,zh,en=spec
    primary=key=='call'
    size=17 if primary else 19 if w==h else 14
    label=zh if locale=='zh' else en
    fontsize=(14 if locale=='zh' else 12) if primary else (11 if locale=='zh' else 9)
    f=ImageFont.truetype('msyhbd.ttc',3*fontsize,index=1)
    width=f.getlength(label)/3
    iconx=9 if primary else (w-size)/2 if w==h else (w-width-size-4)/2
    fill=('#624345' if hover else '#392a30') if primary else ('#ffe2a3' if hover else '#fff9ed')
    extra=''
    if primary:
        extra='<circle cx="17.5" cy="17.5" r="13" fill="#ffcd61"/>'
        extra+=''.join(f'<path d="M{105+i*4} {17.5-height/2}v{height}" stroke="#ffd47a" stroke-width="2.2"/>' for i,height in enumerate([4,9,15,9,4]))
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
    <g stroke-linecap="round" stroke-linejoin="round">
    <rect y="1" width="{w}" height="{h-1}" rx="{(h-1)/2}" fill="#a4816c"/>
    <rect x=".8" y=".8" width="{w-1.6}" height="{h-4}" rx="{(h-4)/2}" fill="{fill}" stroke="{'#fff7df' if primary else '#e6cbb0'}" stroke-width="1.6"/>
    {extra}<g transform="translate({iconx} {(h-2-size)/2}) scale({size/24})" fill="none" stroke="#493135" stroke-width="2">{ICONS[key]}</g></g></svg>"""
    im=render(svg,(w*3,h*3))
    pen=ImageDraw.Draw(im)
    if primary:
        pen.text((35*3,17*3),label,font=f,anchor='lm',fill='#fff6e4')
    elif w!=h:
        pen.text(((iconx+size+4)*3,(h/2-2)*3),label,font=f,anchor='lm',fill='#402e31')
    return im.resize((w,h),Image.Resampling.LANCZOS)

def menu():
    for locale in ('zh','en'):
        canvas=Image.new('RGBA',(layout.W,layout.H))
        canvas.alpha_composite(illustration(art('idle',0),layout.SPRITE),layout.ART)
        for spec in layout.BUBBLES:
            for hover in (0,1):
                im=button(spec,locale,hover)
                im.save(OUT/f'ui_{spec[0]}_{locale}{hover}.png')
                if not hover:
                    canvas.alpha_composite(im,layout.bubble_geometry(spec)[:2])
        canvas.save(PREVIEW/f'menu-{locale}.png')

def preview(pose):
    frames=[]
    for i in range(COUNTS[pose]):
        a=illustration(art(pose,i/(COUNTS[pose]-1)),(W,H))
        bg=Image.new('RGB',a.size,'#f3e4cd')
        bg.paste(a,(0,0),a)
        frames.append(bg)
    frames[0].save(PREVIEW/f'{pose}.gif',save_all=True,append_images=frames[1:],loop=0,
                   duration=[1000//FPS]*(len(frames)-1)+[700],disposal=2)

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    static_assets()
    menu()
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(sprite_pose,COUNTS))
        list(pool.map(preview,('scratch','rub')))





