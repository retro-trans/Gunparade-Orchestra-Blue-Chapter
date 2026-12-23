// Art lettering for the result banners and the mail-order sign, in their
// original palettes. Keep all image offsets and texture dimensions intact.
const assert=require('node:assert/strict')
const {tex}=require('./tim2.cjs')
function nearest(t,rgb){
  let best=0,error=Infinity
  for(const [n,[r,g,b,a]] of t.colors.entries()){
    if(a<244)continue
    const d=(r-rgb[0])**2+(g-rgb[1])**2+(b-rgb[2])**2
    if(d<error){best=n;error=d}
  }
  assert(error<Infinity)
  return best
}
function art(id,data,layout,labels,raster,scale){
  const old=Buffer.from(data),bounds=[]
  assert(labels.length===layout.boxes.length)
  assert([104,2253,11011,13509,13513].includes(id))
  const count=id===13513?4:1
  assert(data.readUInt16LE(6)===count)
  const changed=new Uint8Array(data.length)
  for(let i=0;i<labels.length;i++){
    const [x,y,w,h,pic]=layout.boxes[i]
    const t=tex(data,pic),s=labels[i]
    assert(t.bits===8&&x>=0&&y>=0&&x+w<=t.w&&y+h<=t.h)
    const put=(u,v,c)=>{
      assert(u>=0&&v>=0&&u<w&&v<h&&c>=0&&c<256)
      const p=t.first+(y+v)*t.w+x+u
      data[p]=c
      changed[p]=1
    }
    if(id===104){
      // The heading follows the skewed top edge of the open folder.
      const orig=tex(old,0),g=raster(s,24,1),mask=scale(g,155,20)
      assert(g.w<=206&&t.w===640&&t.h===448)
      for(let j=0;j<h;j++)for(let k=0;k<w;k++){
        const X=x+k-379,Y=y+j-125
        const u=(X*.72+Y*.69)/.9801,v=(Y*.838-X*.546)/.9801
        if(Math.abs(u)>78||v< -18||v>20)continue
        let ink=0
        for(const dx of [-.25,.25])for(const dy of [-.25,.25])
          ink+=mask(Math.floor(77.5+u+dx),Math.floor(10+v+dy))*.25
        const paper=orig.colors[orig.get(x+k+Math.round(.69*(v-23)),y+j+Math.round(.72*(23-v)))]
        const fade=Math.min(1,79-Math.abs(u),(.5*(v+19)),(.5*(21-v)))
        const base=orig.colors[orig.get(x+k,y+j)]
        const rgb=[74,77,55].map((c,m)=>base[m]*(1-fade)+fade*(ink*c+(1-ink)*paper[m]))
        put(k,j,nearest(t,rgb))
      }
    }else if(id===2253){
      const [light,shade]=[
        [[255,244,150],[203,111,0]], [[255,169,102],[177,0,0]],
        [[255,230,40],[133,74,0]], [[82,225,255],[0,36,193]],
        [[195,191,195],[43,40,39]]
      ][i]
      const g=raster(s,24,1),W=Math.min(w-18,Math.round(g.w*2.4)),H=s.length>9?44:52
      const mask=scale(g,W,H)
      const outline=nearest(t,[0,0,0]),bevel=nearest(t,shade.map(c=>c*.42))
      for(let v=0;v<h;v++){
        const dy=v-Math.floor((h-H-4)/2)
        const f=Math.min(1,Math.max(0,(dy/H-.06)*1.2))
        const blend=f<.45?Math.pow(f/.45,1.7)*.85:1-(1-f)*.68
        const ink=nearest(t,light.map((c,k)=>c*(1-blend)+shade[k]*blend))
        for(let u=0;u<w;u++){
          const dx=u-Math.floor((w-W-5)/2)
          let color=254
          const near=(x,y)=>Math.max(mask(x,y),mask(x-2,y),mask(x+2,y),mask(x,y+2),mask(x,y-2),mask(x-1,y-1),mask(x+1,y+1))
          for(let d=4;d>=0;d--)if(near(dx-d,dy-d)>.32){color=d<2?bevel:outline;break}
          const opacity=mask(dx,dy)
          if(opacity>.72)color=ink
          else if(opacity>.08)color=nearest(t,t.colors[ink].slice(0,3).map((v,k)=>v*opacity+(1-opacity)*t.colors[bevel][k]))
          put(u,v,color)
        }
      }
    }else if(id===11011){
      // The award face has a legible heading above a blurred recipient.
      // Interpolate the metal behind the title from unlettered margins.
      const g=raster(s,18,1),mask=scale(g,g.w,13)
      assert(g.w<w)
      for(let v=0;v<h;v++){
        const L=t.colors[t.get(x-1,y+v)],R=t.colors[t.get(x+w,y+v)]
        for(let u=0;u<w;u++){
          const a=mask(u-Math.floor((w-g.w)/2),v-2)
          const rgb=L.slice(0,3).map((n,k)=>Math.round((n+(R[k]-n)*u/w)*(1-a)))
          put(u,v,nearest(t,rgb))
        }
      }
    }else if(id===13509){
      // Banners are sampled as a whole. Retain the medal on the left.
      const head=i%2===0,n=i>>1
      const tone=[
        [[255,255,227],[243,156,9],[153,0,0]],
        [[255,179,232],[236,34,160],[19,108,44]],
        [[211,231,255],[10,47,246],[232,224,164]]
      ][n]
      const g=raster(s,head?24:18,head?2:0)
      const H=head?h-30:16,W=head?w-44:Math.min(w-6,Math.round(g.w*1.32))
      const mask=scale(g,W,H)
      const shadow=head?6:1
      for(let v=0;v<h;v++){
        const f=Math.max(0,Math.min(1,(v-9)/H))
        const ink=nearest(t,head?tone[0].map((c,k)=>c*(1-f)+tone[1][k]*f):[255,255,240])
        const edge=nearest(t,head?tone[2]:[64,49,56])
        for(let u=0;u<w;u++){
          if(n===0&&head&&u<6&&v>37&&v<74)continue
          if(n===2&&!head&&u<6&&v<9)continue
          const a=u-Math.floor((w-W)/2+(head?8-18*f:0)),b=v-Math.floor((h-H-shadow)/2)
          const opacity=(a,b)=>head?Math.max(mask(a,b),mask(a-1,b),mask(a-2,b)):mask(a,b)
          let c=1
          for(let j=shadow;j>=1;j--)if(opacity(a-j,b-j)>.34)c=edge
          const cover=opacity(a,b)
          if(cover>.65)c=ink
          else if(cover>.13)c=nearest(t,t.colors[ink].slice(0,3).map((value,k)=>value*cover+t.colors[c][k]*(1-cover)))
          put(u,v,c)
        }
      }
    }else if(pic===1){
      // Lower arc of the shopping logo. Coordinates in ellipse space.
      const g=raster(s,18,1),W=87,H=11,mask=scale(g,W,H)
      const white=nearest(t,[250,237,237]),dark=nearest(t,[38,0,1])
      for(let v=0;v<h;v++)for(let u=0;u<w;u++){
        const dx=(x+u-79)*.95,dy=y+v-74
        const r=Math.hypot(dx,dy),angle=Math.atan2(dx,dy)
        if(r<56.5||r>73||Math.abs(angle)>.704)continue
        const a=Math.round(W/2+angle*66),b=Math.round(r-59)
        const fill=mask(a-1,b-1)>.26?dark:nearest(t,[144-v*.45,10-v*.25,22-v*.23])
        const c=nearest(t,t.colors[white].slice(0,3).map((n,k)=>n*mask(a,b)+t.colors[fill][k]*(1-mask(a,b))))
        put(u,v,c)
      }
    }else{
      assert(pic===2&&w===160&&h===40)
      const g=raster(s,24,2),mask=scale(g,137,25)
      for(let v=0;v<h;v++)for(let u=0;u<w;u++){
        const a=u-Math.floor(13-v*.21),b=v-5
        const cover=(a,b)=>Math.max(mask(a,b),mask(a-1,b),mask(a-2,b))
        put(u,v,cover(a,b)>.40?14-Math.floor(v/6):cover(a-3,b-3)>.25?5:15)
      }
    }
    bounds.push({cell:i,pic,x,y,w,h})
  }
  for(let i=0;i<data.length;i++)if(!changed[i])assert.equal(data[i],old[i])
  return {t:tex(data,0),bounds}
}
module.exports={art,nearest}
