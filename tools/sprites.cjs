// Compile English UI strings with the disc's font, metrics and original indexed palettes.
const {file,tex,png,catalog,root}=require('./tim2.cjs')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'))
const layouts=read('ui/sprites.json')
const dir='translation/en/ui/'
const labels=read(dir+(fs.existsSync(path.join(root,dir+'sprites.json'))?'sprites.json':'sprites.en.json'))
assert.deepEqual(Object.keys(labels),Object.keys(layouts))
const original=id=>{
  const b=fs.readFileSync(file(id))
  assert.equal(createHash('sha256').update(b).digest('hex'),catalog[id].sha256)
  return tex(b,id===13513?0:undefined)
}
const fonts={18:original(10851),24:original(10852)}
function raster(line,size,track=0) {
  assert(/^[ -~]+$/.test(line))
  const f=fonts[size],cw=f.w/16
  let w=0,strokes=[]
  for(let c of line){
    const n=c.charCodeAt(0)-32,baseX=n%16*cw,baseY=Math.floor(n/16)*size
    let min=cw,max=-1,points=[]
    for(let y=0;y<size;y++)for(let x=0;x<cw;x++){
      const a=f.colors[f.get(baseX+x,baseY+y)][3]
      if(a){min=Math.min(min,x);max=Math.max(max,x);points.push([x,y,a])}
    }
    for(let [x,y,a] of points)strokes.push([x-min+w,y,a])
    w+=track+(max<0?(size===24?6:4):Math.min(cw,2*Math.floor((max-min+3)/2)))
  }
  let top=Math.min(...strokes.map(p=>p[1])),bottom=Math.max(...strokes.map(p=>p[1]))
  const h=bottom-top+1
  w=Math.max(...strokes.map(p=>p[0]))+1
  let pixels=new Uint8Array(w*h)
  for(let [x,y,a] of strokes)pixels[(y-top)*w+x]=a
  return {w,h,pixels}
}
function scale(g,width,height) {
  // Area coverage matters when condensing a label into a short cell.
  const out=new Uint8Array(width*height)
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    let x0=x*g.w/width,x1=(x+1)*g.w/width,y0=y*g.h/height,y1=(y+1)*g.h/height
    let ink=0
    for(let u=Math.floor(x0);u<x1;u++)for(let v=Math.floor(y0);v<y1;v++){
      ink+=g.pixels[u+v*g.w]*(Math.min(x1,u+1)-Math.max(x0,u))*(Math.min(y1,v+1)-Math.max(y0,v))
    }
    out[x+y*width]=Math.min(255,Math.round(ink/((x1-x0)*(y1-y0))*1.14))
  }
  return (x,y)=>x<0||x>=width||y<0||y>=height?0:out[x+y*width]/255
}
function painter(t,style,bg,tint){
  const front=tint||{blue:[219,252,255],tab:[219,252,255],white:[255,255,255],gray:[110,110,110],dim:[119,119,119],navy:[50,64,137]}[style]
  const edge=['blue','tab'].includes(style)?[52,153,254]:[0,0,0]
  const memo=new Map()
  return (a,e)=>{
    if(a+e===0)return bg
    const key=Math.round(a*15)*16+Math.round(e*15)
    if(memo.has(key))return memo.get(key)
    const base=t.colors[bg],remain=(1-a)*(1-e)*base[3]/255,alpha=a+(1-a)*e+remain
    const goal=front.map((c,i)=>(a*c+(1-a)*e*edge[i]+remain*base[i])/alpha)
    let score=Infinity,best
    for(let i=0;i<t.colors.length;i++){
      const v=t.colors[i]
      const d=goal.reduce((s,c,k)=>s+(c-v[k])**2*alpha**2,0)+3*(alpha*255-v[3])**2
      if(d<score){score=d;best=i}
    }
    memo.set(key,best)
    return best
  }
}
function compile(id,layout,strings,source) {
  const t=source||original(id),bounds=[],used=new Uint8Array(t.w*t.h)
  assert.equal(layout.boxes.length,strings.length)
  if(layout.art)return require('./graphic_text.cjs').art(id,t.data,layout,strings,raster,scale)
  const {bg,align,font=18,ink=15,tracking}=layout
  const sharedColor=painter(t,layout.style,bg)
  const before=Buffer.from(t.data)
  if(layout.medals)assert(id===13484&&t.bits===8)
  function put(x,y,v){
    assert(x>=0&&x<t.w&&y>=0&&y<t.h && v>=0&&v<t.colors.length)
    const xy=y*t.w+x
    if(t.bits===8)t.data[t.first+xy]=v
    else {
      const p=t.first+(xy>>1),s=(xy&1)*4
      t.data[p]=(t.data[p]&~(15<<s))|(v<<s)
    }
  }
  if(layout.clear)t.data.fill(bg,t.first,t.palette)
  for(let i=0;i<strings.length;i++) {
    const [x,y,w,h,limit=w]=layout.boxes[i],s=strings[i]
    const style=layout.styles?.[i] || (i>=layout.dimFrom?'dim':layout.style)
    const cellBG=layout.bgCells?.[i]??bg
    const color=layout.perCell||layout.tints?.[i]||style!==layout.style||cellBG!==bg
      ?painter(t,style,cellBG,layout.tints?.[i]):sharedColor
    // Mood badges have a different vertical gradient for each disc.
    // Sample a clear column per row before replacing the center lettering.
    const fill=layout.medals && Array.from({length:h},(_,j)=>t.get(x+14,y+Math.max(10,Math.min(j,49))))
    for(let j=0;j<h;j++)for(let k=0;k<w;k++){
      const n=(y+j)*t.w+x+k
      assert(!used[n],'Overlapping cell '+id+' '+i)
      used[n]=1
      if(fill){
        if(Math.hypot(k-29.5,j-29.5)<=26)put(x+k,y+j,fill[j])
      }else if(layout.warnings){
        assert(id===13220&&t.w===360&&t.h===56)
        const X=k-29.5,Y=y+j-27.5
        const red=i===6?Math.abs(Math.abs(X)-Math.abs(Y))<5:Math.abs(X)<(Y+28)*0.49
        put(x+k,y+j,red?130:0)
      }else if(layout.bands){
        assert(id===1637&&t.bits===8)
        put(x+k,y+j,t.get(x+k,layout.bands[i]))
      }else if(layout.injury){
        assert(id===2198&&t.bits===8)
        const row=y+j,dx=Math.abs(k-29.5),dy=Math.abs(row-24.5)
        const mark=i===6?Math.abs(dx-1.15*dy)<7.5:
          dx<=.56*row+.5&&(row>=42||dx>.56*row-8.5)
        put(x+k,row,mark&&row<50?122:bg)
      }else if(layout.pill){
        assert(id===2264)
        put(x+k,y+j,j>=8&&j<30?5:bg)
      }else if(id===2425){
        // Preserve the warning's red gradient under the new lettering.
        assert(t.bits===8&&w===36&&h===19)
        put(x+k,y+j,j<7?bg:Math.min(124+j,140))
      }else if(id===10949 && j===0)put(x+k,y,11)
      else if(layout.wordmark!==i)put(x+k,y+j,cellBG)
    }
    if(!s)continue
    if(layout.wordmark===i){
      // Horizontal title strip. Keep the slant of the lettering and the
      // wing visible outside the right edge. Indices are specific to this CLUT.
      assert([13556,13557,13558].includes(id)&&t.bits===8&&x===0&&y===195&&w===256&&h===28)
      const old=Buffer.from(t.data)
      const g=raster(s,24,3),width=230,height=17
      assert(g.w<=width*1.25&&g.h===18)
      const mask=scale(g,width,height)
      const inkAt=(u,v)=>Math.max(mask(u,v),mask(u-1,v)*.76)
      const ref=[43,255,251,249,247,245,205,101,145,180,211,223]
      const shades={
        13556:[45,255,247,241,238,235,173,81,117,132,179,201],
        13557:[42,255,249,246,246,246,193,70,83,174,193,221],
        13558:ref
      }[id]
      const stripe=[43,255,251,249,249,249,249,249,249,247,247,247,247,247,
                    245,245,245,245,245,245,245,245,245,245,245,249,205,43]
      for(let j=0;j<h;j++)for(let k=0;k<w;k++){
        const pos=k-(h-1-j)*.48,u=Math.floor(pos),fraction=pos-u
        if(u>=w-13)continue
        if(u<0){put(x+k,y+j,bg);continue}
        const a=inkAt(u-6,j-5)*(1-fraction)+inkAt(u-5,j-5)*fraction
        const n=a>.68?101:a>.49?145:a>.32?180:a>.18?211:a>.08?223:stripe[j]
        put(x+k,y+j,shades[ref.indexOf(n)])
      }
      // The old title is the only red lettering on this indexed texture.
      // Verify the whole word, including the low stroke near the left end.
      for(let n=0;n<t.w*t.h;n++){
        const off=t.first+n,[r,g,b]=t.colors[old[off]]
        const col=n%t.w,row=Math.floor(n/t.w)
        if(row<y||row>=y+h||col>=w)assert.equal(t.data[off],old[off])
        if(r>b+40&&r>g+50&&!(id===13557&&((col===148&&row===67)||(col===216&&row===182))))assert(row>=y&&row<y+h&&col<w-13)
      }
      bounds.push({cell:i,x,y,w,h})
      continue
    }
    let room=limit
    if(style==='tab'){
      room=id===10946?limit:Math.min(w,Math.max(47,raster(s,font).w+18))
      for(let j=0;j<h;j++)for(let k=0;k<room;k++){
        const dx=Math.max(0,9-k,k-room+10),dy=j-10,r=Math.hypot(dx,dy)
        if(id===10946){
          if(r<10.5)put(x+k,y+j,r>9.5?8:r>8.5?14:r>7.5?8:0)
        }else if(r<10)put(x+k,y+j,r>8.4?9:1)
      }
    }
    let g=raster(s,font,tracking)
    if(layout.small){
      const tiny=require('./hud_font.cjs').small(s)
      const w=tiny.w,h=tiny.h*2
      g={w,h,pixels:Uint8Array.from({length:w*h},(_,n)=>255*tiny.get(n%w,Math.floor(n/w/2)))}
    }
    let height=Math.min(ink,h-2,g.h),width=Math.min(layout.maxInkWidth||room,room-(style==='tab'?12:3),g.w)
    if(layout.small&&id===1518&&w>35)width=Math.min(w-3,Math.round(g.w*1.25))
    if(fill)width=Math.min(46,width)
    if(style==='navy'&&i<2){width=Math.min(g.w+6,room-4);height=20}
    const top=style==='navy'&&i<2?28+26*i:y+Math.floor((h-height)/2)
    // Keep repeated words on the same nibble boundary in INFO_B.
    const origin=x+(align==='left'?1:Math.floor((room-width+(layout.inset||0))/2))
    const left=id===13534?origin&~1:origin
    assert(width>=g.w*0.53 && height>=4,'Too small '+id+' '+s+' '+width+'/'+g.w)
    const get=scale(g,width,height)
    const halo=['blue','tab'].includes(style)||layout.outline
    for(let j=-1;j<=height;j++)for(let k=-1;k<=width;k++){
      const a=get(k,j)
      const e=halo?Math.max(get(k-1,j),get(k+1,j),get(k,j-1),get(k,j+1),
        .65*get(k-1,j-1),.65*get(k-1,j+1),.65*get(k+1,j-1),.65*get(k+1,j+1)):0
      if(a+e>0){
        let c=color(a,e)
        if(layout.bands){
          if(a<.12&&e<.22)continue
          c=a>.65?255:a>.42?227:a>.25?185:1
        }
        if(layout.levels)c=layout.levels[c]
        put(left+k,top+j,c)
      }
    }
    bounds.push({cell:i,x:left,y:top,w:width,h:height})
  }
  if(!layout.clear){
    const src=tex(before)
    for(let y=0;y<t.h;y++)for(let x=0;x<t.w;x++)
      if(!used[y*t.w+x])assert.equal(t.get(x,y),src.get(x,y),'Outside cell '+id)
  }
  return {t,bounds}
}
function run(){
  const args=process.argv.slice(2),binary=args[0]==='--pack',all=args[0]==='--list'
  const seen=new Set()
  for(const [key,layout]of Object.entries(layouts))for(const id of layout.ids){
    assert(!seen.has(id));seen.add(id)
    if(!binary&&!all&&!args.includes(String(id)))continue
    const {t,bounds}=compile(id,layout,labels[key])
    if(binary){
      const head=Buffer.alloc(8)
      head.writeUInt32LE(id);head.writeUInt32LE(t.data.length,4)
      process.stdout.write(head);process.stdout.write(t.data)
    }else if(all)console.log(id,catalog[id].name,t.w,t.h,bounds.length,JSON.stringify(bounds[0]),labels[key][0])
    else for(const pic of new Set(bounds.map(b=>b.pic||0))){
      const view=tex(t.data,pic)
      console.log(id,view.w,view.h,view.bits,png(view).toString('base64'))
    }
  }
}
if(require.main===module)run()
module.exports={compile,layouts,labels,raster,scale}
