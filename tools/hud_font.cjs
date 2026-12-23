// Hand-set narrow pixel alphabet for the small HUD inside tutorial screenshots.
// Each hex digit is a row, most significant lit column on the left.
const patterns={
 A:'699f999',B:'e99e99e',C:'7988887',D:'e99999e',E:'f88e88f',F:'f88e888',
 G:'798b997',H:'999f999',I:'7222227',J:'7111196',K:'99aca99',L:'888888f',
 M:'9ff9999',N:'9ddbb99',O:'6999996',P:'e99e888',Q:'69999a5',R:'e99ea99',
 S:'788611e',T:'7222222',U:'9999996',V:'5555552',W:'99999f6',X:'5552555',
 Y:'5552222',Z:'f11248f',
 a:'0061757',b:'4465556',c:'0034443',d:'1135553',e:'0025743',f:'124e444',
 g:'00355316',h:'4465555',i:'1011111',j:'10111112',k:'4455655',l:'2222221',
 m:'00ebbbb',n:'0065555',o:'0025552',p:'00655564',q:'00355531',r:'0056444',
 s:'0034216',t:'2272221',u:'0055553',v:'0055552',w:'0099ff6',x:'0055255',
 y:'00555316',z:'0071247',
 '0':'2555552','1':'2622227','2':'6112247','3':'6112116','4':'1555711',
 '5':'7446116','6':'3446552','7':'7111222','8':'2552552','9':'2553116',
 ' ':'000','-':'0007000','.':'0000001',',':'00000012',"'":'1100000',
 '/':'1112444','!':'1111101',':':'0010010','+':'0027200','(':'1222221',')':'2111112',
 '%':'5502055','&':'4aa4a95','?':'6912202'
}
function small(s){
  const cols=[]
  let h=7
  for(const c of s){
    if(!(c in patterns))throw Error('No pixel glyph for '+c)
    const rows=({V:[17,17,17,17,10,10,4],W:[17,17,17,21,21,21,10],M:[17,27,21,21,17,17,17],N:[17,25,25,21,19,19,17]})[c]||Array.from(patterns[c],n=>parseInt(n,16))
    h=Math.max(h,rows.length)
    for(let mask=c===' '?2:2**Math.floor(Math.log2(Math.max(...rows)));mask>=1;mask>>=1)
      cols.push(rows.map(r=>r&mask?1:0))
    cols.push([])
  }
  return {w:cols.length-1,h,get:(x,y)=>cols[x]?.[y]||0}
}
module.exports={small}
