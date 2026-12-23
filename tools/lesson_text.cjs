// Localize only the text cells of the original 20-picture TIM2s.
const {background}=require('./lesson_art.cjs')
const {raster,scale}=require('./sprites.cjs')
const {small}=require('./hud_font.cjs')
const {root,catalog,png}=require('./tim2.cjs')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'))
const groups=read('ui/lesson.json'),dir='translation/en/ui/'
const en=read(dir+(fs.existsSync(path.join(root,dir+'lesson.json'))?'lesson.json':'lesson.en.json'))
assert.deepEqual(Object.keys(groups),Object.keys(en))
const ids=Object.values(catalog).filter(a=>/^TU_(BATTLE|GAKUEN|KUNREN)_\d{3}\.TM2$/.test(a.name)).map(a=>a.id)
const styles={
  ink:[0,0,0],dim:[126,126,126],sky:[175,227,255],muted:[158,158,158],ice:[103,198,255],
  gold:[255,212,80],orange:[255,148,20],lavender:[195,180,241],white:[255,255,255]
}
const paper={menu:[26,24,25],light:[255,255,255],black:[0,0,0],dark:[11,15,20],follow:[64,0,95],
  hold:[1,83,106],normal:[24,15,87],tag:[28,28,19],blue:[0,89,212],red:[89,0,0]}
function compile(id){
  const t=background(id),data=t.tiles[0].data,pre=Buffer.from(data),dirty=new Uint8Array(data.length)
  const memo=new Map(),bounds=[]
  function color(i,r,g,b){
    const key=(i<<24)|(Math.round(r)<<16)|(Math.round(g)<<8)|Math.round(b)
    if(memo.has(key))return memo.get(key)
    let best=Infinity,k
    for(const [n,[a,c,d,o]] of t.tiles[i].colors.entries()){
      const diff=(r-a)**2+1.5*(g-c)**2+(b-d)**2+4*(o-255)**2
      if(diff<best){best=diff;k=n}
    }
    memo.set(key,k)
    return k
  }
  function rgb(x,y){return t.colors[t.get(x,y)].slice(0,3)}
  const mix=(a,b,u)=>a.map((v,i)=>v+(b[i]-v)*u)
  for(const [key,{ids,boxes}]of Object.entries(groups)){
    assert.equal(boxes.length,en[key].length)
    if(!ids.includes(id))continue
    for(const [j,[x,y,w,h,style='white',bg='row',align='center',size=0]]of boxes.entries()){
      const s=en[key][j],tag=id+' '+key+' '+s
      assert(styles[style]&&(paper[bg]||['row','col','left','right'].includes(bg)),tag)
      assert(x>=0&&y>=0&&w>=1&&h>=1&&x+w<=640&&y+h<=448,tag)
      let W=0,H=0,get=()=>0
      if(s){
        const g=small(s)
        if(size===7||(!size&&(h<=12||w<g.w*1.45))){
          W=g.w;H=g.h;get=g.get
        }else{
          const f=raster(s,style==='gold'&&h>=24?24:18,0)
          H=Math.min(size||14,h-2,Math.floor((w-2)*f.h/f.w*1.38))
          W=Math.min(w-2,Math.round(f.w*H/f.h))
          assert(H>=8,tag+' too small at '+H)
          get=scale(f,W,H)
        }
        assert(W<=w&&H<=h,tag+' needs '+W+'x'+H+' in '+w+'x'+h)
      }
      const X=align==='left'?Math.min(1,w-W):Math.floor((w-W)/2),Y=Math.floor((h-H)/2)
      for(let v=0;v<h;v++)for(let u=0;u<w;u++){
        const xx=x+u,yy=y+v,i=(yy>>7)*5+(xx>>7),tile=t.tiles[i]
        const pos=tile.first+(yy%128)*128+xx%128
        assert(!dirty[pos],tag+' overlap '+xx+','+yy)
        dirty[pos]=1
        let base=paper[bg]
        if(!base){
          if(bg==='col')base=mix(rgb(xx,y-1),rgb(xx,y+h),v/h)
          else if(bg==='left')base=rgb(x-1,yy)
          else if(bg==='right')base=rgb(x+w,yy)
          else base=mix(rgb(x-1,yy),rgb(x+w,yy),u/w)
        }
        const a=u-X,b=v-Y
        let fg=styles[style]
        if(style==='gold'&&H>18)fg=mix([255,245,168],[241,140,4],b/H)
        if(style!=='ink'&&style!=='muted'){
          const edge=Math.max(get(a-1,b),get(a+1,b),get(a,b-1),get(a,b+1))
          if(edge)base=mix(base,[0,0,0],edge*.84)
        }
        const rgbOut=mix(base,fg,get(a,b))
        data[pos]=color(i,...rgbOut)
      }
      bounds.push({key,s,x:x+X,y:y+Y,w:W,h:H})
    }
  }
  assert(bounds.length&&data.compare(pre)!==0)
  for(let i=0;i<data.length;i++)if(!dirty[i])assert.equal(data[i],pre[i])
  return {...t,data,bounds}
}
if(require.main===module){
  const args=process.argv.slice(2)
  for(const id of args[0]==='--pack'||args[0]==='--list'?ids:args.map(Number)){
    const t=compile(id)
    if(args[0]==='--pack'){
      const header=Buffer.alloc(8)
      header.writeUInt32LE(id);header.writeUInt32LE(t.data.length,4)
      process.stdout.write(header);process.stdout.write(t.data)
    }else if(args[0]==='--list'){
      const labels=t.bounds.filter(b=>b.s)
      console.log(id,labels.length,JSON.stringify(labels[0]),labels.at(-1).s)
    }else console.log(png(t).toString('base64'))
  }
}
module.exports={compile}
