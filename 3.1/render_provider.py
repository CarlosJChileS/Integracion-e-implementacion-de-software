from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
base=Path(__file__).parent
src=base/'app/src/context/SolicitudesContext.jsx'
lines=src.read_text(encoding='utf-8').splitlines()
# Show the context setup and provider mutation logic as a readable code evidence image.
start=next(i for i,s in enumerate(lines) if s.startswith('const SolicitudesContext'))
end=next(i for i,s in enumerate(lines) if s.startswith('export function useSolicitudes'))
content=lines[start:end]
font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',19)
bold=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',28)
line_h=28; width=1500; height=116+line_h*len(content)+45
im=Image.new('RGB',(width,height),'#f3f4ef'); d=ImageDraw.Draw(im)
d.rounded_rectangle((26,22,width-26,height-22),radius=20,fill='white',outline='#d7ddd5',width=2)
d.text((55,40),'SolicitudesContext.jsx',font=bold,fill='#173c3a')
y=90
for number,line in enumerate(content,start+1):
    d.text((55,y),f'{number:>2}',font=font,fill='#8b9891')
    d.text((105,y),line,font=font,fill='#243c38')
    y+=line_h
im.save(base/'evidencias/provider.png')
