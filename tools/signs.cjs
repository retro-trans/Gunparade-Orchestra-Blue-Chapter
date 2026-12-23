// Compile English lettering into the original indexed GPO-BUFF tile banks.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const {root,catalog,png}=require('./tim2.cjs')
const {raster,scale}=require('./sprites.cjs')
const read=name=>JSON.parse(fs.readFileSync(path.join(root,name),'utf8'))
const layouts=read('ui/signs.json')
const prefix='translation/en/ui/signs'
const labels=read(prefix+(fs.existsSync(path.join(root,prefix+'.json'))?'.json':'.en.json'))
assert.deepEqual(Object.keys(labels),Object.keys(layouts))
const ids=[...new Set(Object.values(layouts).flatMap(g=>g.ids))]
const blend=(a,b,f)=>a.map((v,i)=>v+(b[i]-v)*f)
function bank(id){
  const entry=catalog[id]
  const data=fs.readFileSync(path.join(root,'source','files',String(id).padStart(5,'0')+'_'+entry.name))
  assert.equal(createHash('sha256').update(data).digest('hex'),entry.sha256)
  assert.equal(data.toString('ascii',0,8),'GPO-BUFF')
  const w=data.readUInt16LE(8),h=data.readUInt16LE(10),n=data.readUInt32LE(12)
  assert(w*h===n*4096 && data.length===64+n*5120)
  const pal=Array.from({length:n},(_,t)=>Array.from({length:256},(_,i)=>{
    const p=64+t*5120+4096+4*((i&231)|((i&8)<<1)|((i&16)>>1))
    return Array.from(data.subarray(p,p+4))
  }))
  const tile=(x,y)=>(y>>6)*(w>>6)+(x>>6)
  const pos=(x,y)=>64+tile(x,y)*5120+64*(y&63)+(x&63)
  const rgb=(x,y)=>pal[tile(x,y)][data[pos(x,y)]].slice(0,3)
  function set(x,y,col){
    assert(x>=0&&x<w&&y>=0&&y<h)
    const p=pos(x,y),colors=pal[tile(x,y)],alpha=colors[data[p]][3]
    let best=-1,min=Infinity
    for(let i=0;i<256;i++){
      const c=colors[i]
      if(c[3]!==alpha)continue
      const d=(c[0]-col[0])**2+1.5*(c[1]-col[1])**2+(c[2]-col[2])**2
      if(d<min){min=d;best=i}
    }
    assert(best>=0)
    data[p]=best
  }
  return {data,w,h,rgb,set}
}
function mask(text,w,h,outline){
  const glyph=raster(text,24,1)
  const get=scale(glyph,w,h)
  return (x,y,bg,ink)=>{
    x-=.5;y-=.5
    const X=Math.floor(x),Y=Math.floor(y),dx=x-X,dy=y-Y
    const cover=(i,j)=>get(i,j)*(1-dx)*(1-dy)+get(i+1,j)*dx*(1-dy)+get(i,j+1)*(1-dx)*dy+get(i+1,j+1)*dx*dy
    if(outline){
      let edge=0
      for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++)if(i*i+j*j<=5)edge=Math.max(edge,cover(X+i,Y+j))
      bg=blend(bg,[255,252,231],edge)
    }
    return blend(bg,ink,cover(X,Y))
  }
}
function stamp(t,b,text){
  const [x0,y0,x1,y1,x2,y2,x3,y3]=b.quad
  const w=x1-x0,h=y3-y0,[mx,my]=b.inset
  const lines=b.bamboo?[text.slice(0,3),text.slice(3)]:[text]
  const width=w-2*mx,height=b.chips?25:h-2*my
  const step=height/lines.length
  const masks=lines.map(line=>mask(line,b.vertical?height:width,b.vertical?width:Math.floor(step)-(lines.length>1?3:0),b.outline))
  for(let y=Math.min(y0,y1);y<Math.max(y2,y3);y++){
    for(let x=Math.min(x0,x3);x<Math.max(x1,x2);x++){
      let u=(x+.5-x0)/w,v=0
      for(let pass=0;pass<3;pass++){
        const top=y0+(y1-y0)*u,bot=y3+(y2-y3)*u
        v=(y+.5-top)/(bot-top)
        const left=x0+(x3-x0)*v,right=x1+(x2-x1)*v
        u=(x+.5-left)/(right-left)
      }
      if(u<0||u>=1||v<0||v>=1)continue
      let a=u*w-mx,c=v*h-my,bg=b.fill,ink=b.ink
      if(b.chips){
        // Keep the fingers and curved lower edge of the orange bag.
        const hand=x<292?339-(x-232)*.405:x<310?314:x<316?314+(x-310)*.65:x<319?318+(x-316)*3:333+(x-319)*.48
        if(y>=hand||x<270&&y<283||y<281||x>377-(y-318)*.1)continue
        c=y-283-26*(u-.44)**2
        bg=blend(bg,[255,85,9],.8-u*.5)
      }else if(b.paper){
        bg=t.rgb(x,Math.round(y0+(y1-y0)*u-2))
        if(w<80)bg=blend(bg,b.fill,.17)
        ink=blend(bg,ink,.91)
      }else if(b.plaque){
        const rim=t.rgb(178,235)
        bg=u<.03||u>.97||v<.08||v>.9?rim:blend(rim,[230,219,187],.55)
        ink=rim
      }else if(b.wood||b.bamboo){
        const left=t.rgb(b.wood?179:144,y),right=t.rgb(b.wood?214:181,y)
        bg=b.bamboo?blend(left,right,u):blend(t.rgb(x,270),t.rgb(x,234),.45)
        if(b.wood&&(y===239||y===264)&&u>.17&&u<.83)bg=blend(bg,[250,224,188],.31)
        ink=blend(bg,[250,224,188],b.wood ? .80 : .48)
      }else if(b.outline){
        if((x<207&&y<94&&y>64&&x<202+(y-75)*.3)||(x>428&&y>113))continue
        bg=blend(bg,[255,252,195],Math.sin(u*Math.PI)*Math.sin(v*Math.PI))
      }else if(b.vertical){
        bg=blend(bg,t.rgb(358+(x%7),y),.63)
      }
      const j=Math.floor(c/step)
      let col=bg
      if(b.vertical)col=masks[0](c,width-1-a,bg,ink)
      else if(lines.length===1)col=masks[0](a,c,bg,ink)
      else if(j>=0&&j<lines.length)col=masks[j](a,c-step*j,bg,ink)
      t.set(x,y,col)
    }
  }
}
function compile(id){
  const t=bank(id)
  for(const [k,g] of Object.entries(layouts))if(g.ids.includes(id)){
    assert.equal(g.boxes.length,labels[k].length)
    g.boxes.forEach((b,i)=>stamp(t,b,labels[k][i]))
  }
  return t
}
if(require.main===module){
  const pack=process.argv[2]==='--pack'
  for(let id of pack?ids:process.argv.slice(2).map(Number)){
    assert(ids.includes(id))
    const t=compile(id)
    if(pack){
      const header=Buffer.alloc(8)
      header.writeUInt32LE(id);header.writeUInt32LE(t.data.length,4)
      process.stdout.write(header);process.stdout.write(t.data)
    }else{
      const colors=[],get=(x,y)=>colors.push([...t.rgb(x,y),255])-1
      fs.writeFileSync(path.join(root,'source','lettering-'+id+'.png'),png({...t,colors,get}))
    }
  }
}
module.exports={compile,ids}
