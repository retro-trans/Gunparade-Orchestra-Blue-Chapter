// Offline reader for the 20-picture backgrounds used by the tutorial guides.
// With no IDs, validate all of them. With IDs, emit PNG previews on stdout.
const fs=require('node:fs'),assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const {tex,png,file,catalog}=require('./tim2.cjs')
function background(id) {
  const {name,sha256}=catalog[id]
  assert(/^TU_(BATTLE|GAKUEN|KUNREN)_\d{3}\.TM2$/.test(name))
  const b=fs.readFileSync(file(id))
  assert.equal(createHash('sha256').update(b).digest('hex'),sha256)
  assert.equal(b.readUInt16LE(6),20)
  const tiles=Array.from({length:20},(_,i)=>{
    const t=tex(b,i)
    assert.equal(t.w,128)
    assert.equal(t.h,i<15?128:64)
    assert.equal(t.bits,8)
    return t
  })
  function get(x,y){
    const i=Math.floor(y/128)*5+Math.floor(x/128)
    return i*256+tiles[i].get(x%128,y%128)
  }
  return {w:640,h:448,get,colors:tiles.flatMap(t=>t.colors),tiles}
}
if(require.main===module){
  const ids=process.argv.slice(2).map(Number)
  if(ids.length){
    for(const id of ids)console.log(png(background(id)).toString('base64'))
  }else{
    const entries=Object.values(catalog).filter(x=>/^TU_\w+_\d{3}\.TM2$/.test(x.name))
    for(const {id} of entries)background(id)
    console.log(entries.length,'tutorial backgrounds verified,',entries.length*20,'indexed tiles')
  }
}
module.exports={background}
