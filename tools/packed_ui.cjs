// Indexed command buttons and HUD variants embedded in PS2 texture bundles.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {root,catalog,tex,png}=require('./tim2.cjs')
const {labels,layouts,compile,raster,scale}=require('./sprites.cjs')
const {nearest}=require('./graphic_text.cjs')
const meta=JSON.parse(fs.readFileSync(path.join(root,'ui/packed.json'),'utf8'))
function nested(id,n){
  const d=fs.readFileSync(path.join(root,'source/files',String(id).padStart(5,'0')+'_'+catalog[id].name))
  assert.equal(d.readUInt32LE(0),80)
  assert(n>=0&&n<d.readUInt32LE(4))
  const off=d.readUInt32LE(8+n*8)*4,len=d.readUInt32LE(12+n*8)
  return tex(d.subarray(off,off+len))
}
function draw(t,group){
  const {sheet,cells,boxes}=group
  const en=labels[sheet],before=Buffer.from(t.data),used=new Set()
  assert.equal(t.bits,8)
  const put=(x,y,c)=>{
    assert(x>=0&&x<t.w&&y>=0&&y<t.h&&c>=0&&c<256)
    const pos=t.first+y*t.w+x
    t.data[pos]=c
    used.add(pos)
  }
  if(sheet===1518){
    // This variant omits nine entries and uses a different palette.
    const src=compile(sheet,layouts[sheet],en).t
    assert(t.w===src.w&&t.h===src.h)
    const lut=src.colors.map(([r,g,b,a])=>{
      if(!a){assert.equal(t.colors[243][3],0);return 243}
      let best,err=Infinity
      for(const [i,[u,v,w,z]] of t.colors.entries()){
        const d=(u*z/255-r*a/255)**2+(v*z/255-g*a/255)**2+
          (w*z/255-b*a/255)**2+2*(z-a)**2
        if(d<err){err=d;best=i}
      }
      return best
    })
    for(const i of cells){
      const [x,y,w,h]=layouts[sheet].boxes[i]
      for(let b=y;b<y+h;b++)for(let a=x;a<x+w;a++)
        put(a,b,lut[src.get(a,b)])
    }
  }else{
    assert(sheet===2236&&t.w===224&&t.h===80)
    for(const i of cells){
      const [x,y,w,h]=boxes[i]
      const g=raster(en[i],18,-1),W=Math.min(w-9,g.w),H=Math.min(13,g.h)
      assert(W>=g.w*.55)
      const m=scale(g,W,H)
      const L=x+Math.floor((w-W)/2),T=y+Math.floor((h-H)/2)
      const dark=nearest(t,[0,0,0])
      for(let b=4;b<22;b++){
        let c=t.get(x+4,y+b)
        for(let a=4;a<40;a++){
          const u=x+a-L,v=y+b-T
          const opacity=m(u,v)
          const bg=Math.max(m(u-1,v-1),m(u-1,v-2),m(u,v-1))>.32?dark:c
          put(x+a,y+b,!opacity?bg:nearest(t,t.colors[bg].slice(0,3).map(ch=>ch+(255-ch)*opacity)))
        }
      }
    }
  }
  for(let p=0;p<t.data.length;p++)if(!used.has(p))assert.equal(t.data[p],before[p])
  return t
}
for(const [key,group] of Object.entries(meta)){
  const [id,n]=key.split(':').map(Number)
  const t=draw(nested(id,n),group)
  if(process.argv.includes('--pack')){
    const h=Buffer.alloc(12)
    h.writeUInt32LE(id);h.writeUInt32LE(n,4);h.writeUInt32LE(t.data.length,8)
    process.stdout.write(h);process.stdout.write(t.data)
  }else console.log(key,group.cells.length,png(t).toString('base64'))
}
