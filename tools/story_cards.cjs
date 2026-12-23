// Compile the White Chapter captions into Ao's original 4bpp TUFF cells.
// Input is the 24px sheet and widths. Output is only the caption data.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {catalog,root,png}=require('./tim2.cjs')
const input=fs.readFileSync(0),sheet=input.subarray(96)
assert.equal(sheet.length,13952)
const labels=JSON.parse(fs.readFileSync(path.join(root,'translation/en/ui/story-cards.en.json'),'utf8'))
const preview=process.argv[2]
const round=v=>v%1===.5?Math.floor(v)+(Math.floor(v)&1):Math.round(v)
const letters=Array.from({length:96},(_,i)=>{
  const offset=64+Math.floor(i/16)*24*96+i%16*6
  return Array.from({length:24},(_,y)=>Array.from({length:input[i]},(_,x)=>
    sheet[offset+y*96+(x>>1)]>>(4*(x&1))&15))
})
function spans(n,d){
  return Array.from({length:d},(_,i)=>{
    const parts=[]
    for(let j=Math.floor(i*n/d);j<Math.ceil((i+1)*n/d);j++)
      parts.push([j,Math.min((i+1)*n,(j+1)*d)-Math.max(i*n,j*d)])
    return parts
  })
}
function line(mask,w,h,text,center,limit){
  assert(/^[ -~]+$/.test(text)&&text.trim().length)
  const src=Array.from({length:24},(_,y)=>Array.from(text,c=>letters[c.charCodeAt(0)-32][y]).flat())
  while(!src[0].some(Boolean))src.shift()
  while(!src.at(-1).some(Boolean))src.pop()
  const start=Math.min(...src.map(row=>row.findIndex(Boolean)).filter(i=>i>=0))
  const sw=Math.max(...src.map(row=>row.findLastIndex(Boolean)))+1-start,sh=src.length
  const dh=Math.min(limit,round(sh*1.1)),dw=Math.min(w-8,round(sw*Math.min(1.1,dh/sh*1.08)))
  const x0=(w-dw)>>1, y0=round(center-dh/2)
  assert(dw>=sw*.38&&dh>0&&y0>=0&&y0+dh<=h,text)
  const xs=spans(sw,dw),ys=spans(sh,dh)
  for(let y=0;y<dh;y++)for(let x=0;x<dw;x++){
    let total=0
    for(const [u,a] of xs[x])for(const [v,b] of ys[y])total+=src[v][start+u]*a*b
    mask[(y0+y)*w+x0+x]=round(255*Math.min(1,total/(sw*sh*12)))
  }
}
function encode(data,p,w,h,text){
  const size=w*h/2,mask=new Uint8Array(w*h),lines=text.split('\n'),row=h/lines.length
  lines.forEach((s,i)=>line(mask,w,h,s,(i+.5)*row,Math.min(22,Math.floor(row)-4)))
  const colors=Array.from({length:16},(_,i)=>Array.from(data.subarray(p+size+4+i*4,p+size+8+i*4)))
  const nearest=(ids,score)=>ids.reduce((a,b)=>score(b)<score(a)?b:a)
  const all=colors.map((_,i)=>i),solid=all.filter(i=>colors[i][3]===128)
  const clear=nearest(all,i=>colors[i][3]),outline=!colors[clear][3]
  const levels=[0,128,255].map(v=>nearest(solid,i=>Math.abs(colors[i][0]-v)))
  const lut=Array.from({length:256},(_,v)=>nearest(levels,i=>Math.abs(colors[i][0]-v)))
  const indices=new Uint8Array(w*h).fill(clear)
  if(outline)for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    if(mask[w*y+x]<64)continue
    for(let v=Math.max(0,y-2);v<=Math.min(h-1,y+2);v++)
      indices.fill(levels[0],v*w+Math.max(0,x-2),v*w+Math.min(w,x+3))
  }
  for(let i=0;i<indices.length;i++)if(!outline||mask[i]>=64)indices[i]=lut[mask[i]]
  const bytes=Buffer.alloc(size)
  for(let i=0;i<size;i++)bytes[i]=indices[2*i]|(indices[2*i+1]<<4)
  if(preview) {
    const pal=colors.map(([r,g,b,a])=>[r,g,b,Math.min(a*2,255)])
    process.stdout.write(png({w,h,colors:pal,get:(x,y)=>indices[y*w+x]}))
  }
  return bytes
}
for(const [id,cells] of Object.entries(labels)){
  if(preview&&!preview.startsWith(id+':'))continue
  const data=fs.readFileSync(path.join(root,'source/files',id+'_'+catalog[id].name))
  const u=p=>data.readUInt32LE(p),table=u(48)
  for(const [key,text] of Object.entries(cells)){
    if(preview&&preview!==id+':'+key)continue
    assert(+key<u(table))
    const off=u(table+12+20*key),w=u(off+16),h=u(off+20)
    assert(u(off+28)===13&&u(off+32)===16)
    const bytes=encode(data,off+44,w,h,text)
    if(!preview)process.stdout.write(bytes)
  }
}
