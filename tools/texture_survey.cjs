// Read-only survey of extracted TIM2 sprites for SCPS-15110.
// Rows are previewed locally. Decoded game images never go into the repository.
const fs=require('node:fs'), path=require('node:path')
const {file,catalog,root,png,tex}=require('./tim2.cjs')
const {small}=require('./hud_font.cjs')
const layouts=JSON.parse(fs.readFileSync(path.join(root,'ui','sprites.json'),'utf8'))
const mapped=new Set(Object.values(layouts).flatMap(v=>v.ids))
function list(lo,hi){
  const rows=[]
  for(const {id,name} of catalog){
    if(id<lo||id>hi||!name.endsWith('.TM2')||mapped.has(id)||name.startsWith('TU_'))continue
    const data=fs.readFileSync(file(id))
    const n=data.readUInt16LE(6)
    if(data.toString('ascii',0,4)!=='TIM2'||n>100||!n)throw Error('Inspect '+id)
    for(let i=0;i<n;i++){
      try{
        const t=tex(data,i)
        rows.push({id,name,i,n,w:t.w,h:t.h,bits:t.bits})
      }catch(e){rows.push({id,name,i,n,unsupported:true})}
    }
  }
  return rows
}
function sheet(rows){
  const cw=166,ch=100,cols=6
  const w=cw*cols,h=ch*Math.ceil(rows.length/cols)
  const colors=Array.from({length:256},(_,i)=>[i,i,i,255])
  const buf=Buffer.alloc(w*h,50)
  rows.forEach((r,i)=>{
    const left=i%cols*cw,top=Math.floor(i/cols)*ch
    const f=small(String(r.id)+(r.n===1?'':'-'+r.i))
    for(let y=0;y<7;y++)for(let x=0;x<f.w;x++)if(f.get(x,y))buf[(top+y)*w+left+x]=255
    if(r.unsupported)return
    const t=tex(fs.readFileSync(file(r.id)),r.i)
    const z=Math.max(1,t.w/(cw-2),t.h/(ch-12))
    for(let y=0;y<Math.floor(t.h/z);y++)for(let x=0;x<Math.floor(t.w/z);x++){
      let sum=0,count=0
      for(let j=Math.floor(y*z);j<Math.floor((y+1)*z);j++)for(let k=Math.floor(x*z);k<Math.floor((x+1)*z);k++){
        const [u,v,b,a]=t.colors[t.get(k,j)]
        sum+=(u*.3+v*.58+b*.12)*a/255+95*(255-a)/255
        count++
      }
      buf[(top+10+y)*w+left+x]=Math.round(sum/count)
    }
  })
  return png({w,h,colors,get:(x,y)=>buf[y*w+x]})
}
if(require.main===module){
  const [lo=0,hi=13559,offset]=process.argv.slice(2).map(Number)
  const rows=list(lo,hi)
  if(offset===undefined)console.log(JSON.stringify(rows))
  else{
    const part=rows.slice(offset,offset+48)
    if(!part.length)throw Error('No textures at this offset')
    const dest=path.join(root,'source','texture-survey-'+lo+'-'+hi+'-'+offset+'.png')
    fs.writeFileSync(dest,sheet(part))
    console.log(dest)
  }
}
module.exports={list,sheet}
