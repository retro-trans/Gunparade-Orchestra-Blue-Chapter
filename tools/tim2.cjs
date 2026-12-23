// Read SCPS-15110 indexed textures. No image libraries or cached conversions.
const fs = require('node:fs')
const path = require('node:path')
const {deflateSync,crc32} = require('node:zlib')
const assert = require('node:assert/strict')
const root = path.join(__dirname,'..','work')
const source = path.join(root,'source')
const catalog = JSON.parse(fs.readFileSync(path.join(source,'catalog.json'),'utf8'))
function file(id) {
  const entry=catalog[id]
  assert(entry.id===id && entry.name.endsWith('.TM2'))
  return path.join(source,'files',String(id).padStart(5,'0')+'_'+entry.name)
}
function tex(data,index) {
  assert.equal(data.toString('ascii',0,4),'TIM2')
  const count=data.readUInt16LE(6)
  if(index===undefined){assert.equal(count,1);index=0}
  assert(Number.isInteger(index)&&index>=0&&index<count)
  let pic=data[5]===1 ? 128 : 16
  for(let n=0;n<index;n++){
    const size=data.readUInt32LE(pic)
    assert(size>=48 && pic+size<data.length)
    pic+=size
  }
  const w=data.readUInt16LE(pic+20), h=data.readUInt16LE(pic+22)
  const type=data[pic+19], first=pic+data.readUInt16LE(pic+12)
  const palette=first+data.readUInt32LE(pic+8)
  assert([4,5].includes(type) && (data[pic+18]&127)===3)
  const bits=type===4 ? 4 : 8, size=1<<bits
  assert(palette+size*4<=data.length && w*h*bits/8<=palette-first)
  const colors=Array.from({length:size},(_,n)=>{
    const i=bits===8 && !(data[pic+18]&128) ? (n&~24)|((n&8)<<1)|((n&16)>>1) : n
    const p=palette+4*i
    return [data[p],data[p+1],data[p+2],Math.min(255,data[p+3]*2)]
  })
  function get(x,y) {
    const pos=y*w+x
    return bits===8 ? data[first+pos] : (data[first+(pos>>1)]>>((pos&1)*4))&15
  }
  return {data,w,h,first,palette,bits,colors,get}
}
function png(t) {
  const n=v=>{const b=Buffer.alloc(4);b.writeUInt32BE(v);return b}
  function chunk(title,b) {
    const v=Buffer.concat([Buffer.from(title),b])
    return Buffer.concat([n(b.length),v,n(crc32(v))])
  }
  const {w,h,colors,get}=t
  const lines=Buffer.alloc(h*(w*4+1))
  let j=0
  for(let y=0;y<h;y++) {
    j++
    for(let x=0;x<w;x++)for(let c of colors[get(x,y)])lines[j++]=c
  }
  return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([n(w),n(h),Buffer.from([8,6,0,0,0])])),
    chunk('IDAT',deflateSync(lines)),chunk('IEND',Buffer.alloc(0))])
}
if(require.main===module)for(const id of process.argv.slice(2)) {
  const t=tex(fs.readFileSync(file(Number(id))))
  console.log(id,t.w,t.h,t.bits,png(t).toString('base64'))
}
module.exports={file,tex,png,catalog,root}
