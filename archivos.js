// Copiado de editor-3d/src/nucleo.js (EXPERTOS3D): STL binario, 3MF y ZIP
function stl(list,cab){ let n=0;list.forEach(m=>n+=m.t.length/3);const b=new ArrayBuffer(84+50*n),d=new DataView(b);
  new TextEncoder().encode((cab||"EXPERTOS3D anatomia - BodyParts3D DBCLS CC BY 4.0").slice(0,80)).forEach((c,i)=>d.setUint8(i,c));d.setUint32(80,n,true);let o=84;
  for(const {v,t} of list) for(let i=0;i<t.length;i+=3){const a=t[i]*3,e=t[i+1]*3,c=t[i+2]*3,ux=v[e]-v[a],uy=v[e+1]-v[a+1],uz=v[e+2]-v[a+2],wx=v[c]-v[a],wy=v[c+1]-v[a+1],wz=v[c+2]-v[a+2];
   let x=uy*wz-uz*wy,y=uz*wx-ux*wz,z=ux*wy-uy*wx;const l=Math.hypot(x,y,z)||1;[x/l,y/l,z/l].forEach((q,j)=>d.setFloat32(o+4*j,q,true));
   [a,e,c].forEach((q,j)=>{for(let r=0;r<3;r++)d.setFloat32(o+12+12*j+4*r,v[q+r],true);});o+=50;}
  return new Uint8Array(b); }
const num=x=>{const s=x.toFixed(5);return s.replace(/\.?0+$/,"")||"0";}, esc=s=>String(s).replace(/[<>&"]/g,c=>({"<":"&lt;",">":"&gt;","&":"&amp;",'"':"&quot;"}[c]));
function mf3(list,app){ const p=['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="es" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n<metadata name="Application">'+esc(app||"EXPERTOS3D anatomía 3D")+'</metadata>\n<resources>\n<basematerials id="1">'];
  list.forEach(m=>p.push(`<base name="${esc(m.name)}" displaycolor="${m.color.toUpperCase()}"/>`));p.push("</basematerials>\n");
  list.forEach((m,i)=>{p.push(`<object id="${i+2}" type="model" name="${esc(m.name)}" pid="1" pindex="${i}"><mesh><vertices>`);const v=m.v,t=m.t,a=[];
   for(let j=0;j<v.length;j+=3)a.push(`<vertex x="${num(v[j])}" y="${num(v[j+1])}" z="${num(v[j+2])}"/>`);p.push(a.join(""),"</vertices><triangles>");const b=[];
   for(let j=0;j<t.length;j+=3)b.push(`<triangle v1="${t[j]}" v2="${t[j+1]}" v3="${t[j+2]}"/>`);p.push(b.join(""),"</triangles></mesh></object>\n");});
  p.push("</resources>\n<build>");list.forEach((m,i)=>p.push(`<item objectid="${i+2}"/>`));p.push("</build>\n</model>\n");const e=new TextEncoder();
  return zip([["[Content_Types].xml",'<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'],["_rels/.rels",'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'],["3D/3dmodel.model",p.join("")]].map(([n,d])=>({n,d:e.encode(d)}))); }
async function zip(files){ const T=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;T[n]=c>>>0;}
  const crc=d=>{let c=0xFFFFFFFF;for(let i=0;i<d.length;i++)c=T[(c^d[i])&255]^(c>>>8);return(c^0xFFFFFFFF)>>>0;},out=[],cen=[];let off=0;
  for(const f of files){ const n=new TextEncoder().encode(f.n),c=crc(f.d);let d=f.d,m=0;
   if(window.CompressionStream&&d.length>2e3){try{d=new Uint8Array(await new Response(new Blob([d]).stream().pipeThrough(new CompressionStream("deflate-raw"))).arrayBuffer());m=8;}catch(e){d=f.d;m=0;}}
   const h=new DataView(new ArrayBuffer(30));h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(8,m,true);h.setUint16(12,33,true);h.setUint32(14,c,true);h.setUint32(18,d.length,true);h.setUint32(22,f.d.length,true);h.setUint16(26,n.length,true);out.push(new Uint8Array(h.buffer),n,d);
   const q=new DataView(new ArrayBuffer(46));q.setUint32(0,0x02014b50,true);q.setUint16(4,20,true);q.setUint16(6,20,true);q.setUint16(10,m,true);q.setUint16(14,33,true);q.setUint32(16,c,true);q.setUint32(20,d.length,true);q.setUint32(24,f.d.length,true);q.setUint16(28,n.length,true);q.setUint32(42,off,true);cen.push(new Uint8Array(q.buffer),n);off+=30+n.length+d.length;}
  const cs=cen.reduce((a,x)=>a+x.length,0),e=new DataView(new ArrayBuffer(22));e.setUint32(0,0x06054b50,true);e.setUint16(8,files.length,true);e.setUint16(10,files.length,true);e.setUint32(12,cs,true);e.setUint32(16,off,true);
  return new Uint8Array(await new Blob([...out,...cen,e.buffer]).arrayBuffer()); }
