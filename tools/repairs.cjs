// English labels in the Repairs screen's private indexed texture bank.
const {root,catalog,tex,png}=require('./tim2.cjs')
const fs=require('fs'),path=require('path'),assert=require('node:assert/strict')
const {compile}=require('./sprites.cjs')
const read=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8'))
const layouts=read('ui/repairs.json')
const base='translation/en/ui/repairs'
const labels=read(base+(fs.existsSync(path.join(root,base+'.json'))?'.json':'.en.json'))
assert.deepEqual(Object.keys(labels),Object.keys(layouts))
const data=fs.readFileSync(path.join(root,'source/files/13220_HANGER.BIN'))
assert.equal(require('crypto').createHash('sha256').update(data).digest('hex'),catalog[13220].sha256)
assert.equal(data.readUInt32LE(0),5)
const start=20
assert.equal(data.readUInt32LE(start),15)
const offsets=[start+60,...Array.from({length:14},(_,i)=>start+4*data.readUInt32LE(start+4+i*4)),4*data.readUInt32LE(4)]
for(const [key,layout] of Object.entries(layouts)){
  const i=Number(key)
  const source=tex(data.subarray(offsets[i],offsets[i+1]))
  const {t,bounds}=compile(13220,layout,labels[key],source)
  if(process.argv.includes('--pack'))continue
  if(process.argv.includes('--list'))console.log(i,t.w,t.h,bounds.length,labels[key][0])
  else if(process.argv.includes(key))console.log(i,t.w,t.h,t.bits,png(t).toString('base64'))
}
if(process.argv.includes('--pack'))process.stdout.write(data)
