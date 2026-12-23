"""Read back English pictures from the installed Ao ISO and create an offline gallery."""
import argparse
import base64
import json
import struct
import subprocess
from html import escape
from build import VERSION, OUTPUT
from gpo import DATA, MAIN, ROOT, WORK, TR, archive, load, readat, unpack
import packed_ui
import story_cards

DECODE = """
const {tex,png}=require('./tools/tim2.cjs')
const objects=JSON.parse(require('fs').readFileSync(0,'utf8'))
for(const [w,h,b64] of objects){
  const b=Buffer.from(b64,'base64')
  const colors=Array.from({length:16},(_,i)=>{
    const [r,g,v,a]=b.subarray(w*h/2+4+4*i,w*h/2+8+4*i)
    return [r,g,v,Math.min(255,a*2)]
  })
  const get=(x,y)=>{const n=y*w+x;return b[n>>1]>>(4*(n&1))&15}
  console.log(png(w?{w,h,colors,get}:tex(b)).toString('base64'))
}
"""

def gallery():
    cards=load(story_cards.TEXT)
    sprites=load(TR/'ui/sprites.en.json')
    rows=[]
    images=[]
    def add(group,label,text,bitmap,w=0,h=0):
        rows.append((group,label,text))
        images.append([w,h,base64.b64encode(bitmap).decode()])
    with OUTPUT.open('rb') as f:
        files=archive(f)
        def member(i):
            x=files[i]
            return unpack(readat(f,DATA+x.offset,x.stored),x)
        for i in sorted(packed_ui.SHARED.values()):
            add('Battle',files[i].name,' · '.join(sprites[str(i)]),member(i))
        for key,cells in cards.items():
            i=int(key)
            data=member(i)
            for j,p,n in story_cards.cells(data,min(map(int,cells)),max(map(int,cells))):
                w,h=struct.unpack_from('<II',data,p-28)
                assert n==w*h//2
                add('Stories',files[i].name+' / '+str(j),cells[str(j)],data[p:p+n+68],w,h)
        native=load(TR/'shared_white.en.json')
        for k,s in native.items():
            name='SCPS_151.10' if k.startswith('ee:') else 'OVL_BTL.BIN'
            raw=s.encode('932')+b'\0'
            assert readat(f,MAIN[name][0]+int(k.split(':')[1],16),len(raw))==raw
            rows.append(('Text',k,s))
    result=subprocess.check_output(['node','-e',DECODE],cwd=ROOT,input=json.dumps(images).encode())
    pngs=result.decode().splitlines()
    assert len(pngs)==len(images)==213 and len(rows)==279
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Blue Chapter | English artwork</title>
<style>
body{margin:0 auto;background:#0b1521;color:#eef4fa;font:16px/1.5 system-ui;max-width:930px;padding:24px}
h1{letter-spacing:-.03em;margin:8px 0}small,header{color:#8bd3e5}nav{background:#0b1521;position:sticky;top:0;padding:12px 0}
input,select{font:inherit;padding:8px;border-radius:6px;border:1px solid #567;background:#132739;color:inherit;max-width:60%}
article{border-top:1px solid #365067;padding:18px 0}img{display:block;max-width:100%;height:auto;margin:16px auto}
figure{margin:10px 0;padding:12px;border-radius:6px;background:#253347}p{white-space:pre-line;margin:6px 0}code{color:#a6cedd}
</style><header>GUNPARADE ORCHESTRA · BLUE CHAPTER · '''+VERSION+'''</header>
<h1>English artwork and labels</h1>
<p>34 battle labels on six sheets, 207 story captions and 66 text entries. The artwork below comes from the installed ISO. Story captions contain spoilers.</p>
<nav><select aria-label="Section"><option value="">All sections</option><option>Battle</option><option>Stories</option><option>Text</option></select>
<input type="search" aria-label="Filter entries" placeholder="Search words or file IDs"></nav>''']
    for n,(group,label,text) in enumerate(rows):
        out.append(f'<article data-group="{group}"><small>{group}</small> · <code>{escape(label)}</code>')
        if n<len(pngs):
            out.append(f'<figure><img loading="lazy" alt="{escape(label)}" src="data:image/png;base64,{pngs[n]}"></figure>')
        out.append('<p>'+escape(text)+'</p></article>')
    out.append('''<script>
const s=document.querySelector('select'),q=document.querySelector('input')
function filter(){for(const a of document.querySelectorAll('article'))
a.hidden=!!(s.value&&a.dataset.group!==s.value)||!a.textContent.toLowerCase().includes(q.value.toLowerCase());scrollTo(0,0)}
s.onchange=q.oninput=filter
</script></html>''')
    print('Samples',rows[0],rows[6],rows[-1])
    return '\n'.join(out)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    path=WORK/'ui'/('english-gallery-'+VERSION+'.html')
    args=parser.parse_args()
    content=gallery()
    print('Gallery',path,len(content),'characters')
    if args.write:path.write_text(content,encoding='utf8')
