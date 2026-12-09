/* Millimetre-space mesh geometry and cameras for a GPU-independent workcell. */
const WorkcellGeometry = (() => {
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
  const unit = a => mul(a, 1 / (Math.hypot(...a) || 1));
  const along = (a, b, t) => add(a, mul(sub(b, a), t));
  const up = [0, 0, 1];

  // Each turned part is described by its lathe profile (fractional height and radius).
  function revolved(faces, a, b, profile, material, sides = 14) {
    const axis = unit(sub(b, a));
    const u = unit(cross(Math.abs(axis[2]) < .85 ? up : [0,1,0], axis));
    const v = cross(axis, u);
    const directions = Array.from({length:sides}, (_, i) => {
      const angle = 2 * Math.PI * i / sides;
      return add(mul(u,Math.cos(angle)), mul(v,Math.sin(angle)));
    });
    const rings = profile.map(([t,r]) => {
      const center = along(a,b,t);
      return directions.map(dir => add(center,mul(dir,r)));
    });
    face(faces, [...rings[0]].reverse(), material);
    for (let k=1; k<rings.length; k++) {
      for (let i=0; i<sides; i++) {
        const j=(i+1)%sides;
        face(faces,[rings[k-1][i],rings[k-1][j],rings[k][j],rings[k][i]],material);
      }
    }
    face(faces,rings[rings.length-1],material);
  }
  function face(list, vertices, material) {
    const normal = unit(cross(sub(vertices[1],vertices[0]),sub(vertices[2],vertices[0])));
    list.push({vertices, normal, material});
  }
  function box(list, center, size, material) {
    const pts = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]]
      .map(p=>p.map((sign,i)=>center[i]+sign*size[i]/2));
    for(const side of [[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
      face(list,side.map(i=>pts[i]),material);
  }
  function cylinder(list,a,b,r,material,sides=14) {
    revolved(list,a,b,[[0,r],[1,r]],material,sides);
  }
  function camera(w,h,view,yaw,elevation) {
    let eye, right;
    if(view==="top") {eye=[0,0,1];right=[1,0,0];}
    else if(view==="side") {eye=[0,-1,0];right=[1,0,0];}
    else if(view==="end") {eye=[1,0,0];right=[0,1,0];}
    else {
      eye=[Math.cos(yaw)*Math.cos(elevation),Math.sin(yaw)*Math.cos(elevation),Math.sin(elevation)];
      right=unit(cross(up,eye));
    }
    const vertical=cross(eye,right), center=[150,19,26], perspective=view==="orbit";
    function flat(p) {
      const relative=sub(p,center), depth=dot(eye,relative), zoom=perspective ? 770/(770-depth) : 1;
      return [dot(right,relative)*zoom,-dot(vertical,relative)*zoom,depth];
    }
    const bounds=[];
    for(const x of [-25,325])for(const y of [-57,104])for(const z of [-33,112])bounds.push(flat([x,y,z]));
    const xs=bounds.map(p=>p[0]), ys=bounds.map(p=>p[1]);
    const l=Math.min(...xs),r=Math.max(...xs),t=Math.min(...ys),b=Math.max(...ys);
    const scale=Math.min(w*.94/(r-l),h*.87/(b-t));
    function project(p) {
      const q=flat(p);
      return [w/2+(q[0]-(l+r)/2)*scale,h*.50+(q[1]-(t+b)/2)*scale,q[2]];
    }
    return {project,eye,right,vertical,scale,perspective,position:add(center,mul(eye,770))};
  }
  const light=unit([-.45,-.65,.86]), rim=unit([.65,.65,.40]);
  function shade(m,n,eye) {
    const diffuse=Math.max(0,dot(n,light)), edge=Math.max(0,dot(n,rim));
    const spec=Math.pow(Math.max(0,dot(n,unit(add(eye,light)))),m.gloss || 15);
    const brightness=.55+.47*diffuse+.1*edge+.09*Math.max(0,n[2]);
    const rgb=m.color.map((value,i)=>Math.min(255, Math.round(value*brightness+spec*(m.shine || 0)+[1,4,6][i])));
    return "rgb("+rgb.join(",")+")";
  }
  function paint(ctx, faces, cam) {
    const projected=[];
    for(const f of faces) {
      const direction=cam.perspective ? unit(sub(cam.position,f.vertices[0])) : cam.eye;
      if(dot(f.normal,direction)<.002)continue;
      const points=f.vertices.map(cam.project);
      projected.push({points, depth:points.reduce((sum,p)=>sum+p[2],0)/points.length,
                      fill:shade(f.material,f.normal,direction)});
    }
    projected.sort((a,b)=>a.depth-b.depth);
    for(const f of projected) {
      ctx.beginPath(); f.points.forEach(([x,y],i)=>i ? ctx.lineTo(x,y) : ctx.moveTo(x,y)); ctx.closePath();
      ctx.fillStyle=f.fill;ctx.fill();
      // A thin matching stroke closes antialiasing seams between neighboring faces.
      ctx.strokeStyle=f.fill;ctx.lineWidth=.55;ctx.stroke();
    }
  }
  function stroke(ctx,points,color,width=1,dash=[]) {
    if(!points.length)return;
    ctx.beginPath();points.forEach(([x,y],i)=>i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
    ctx.lineJoin="round";ctx.lineCap="round";ctx.strokeStyle=color;ctx.lineWidth=width;
    ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([]);
  }
  function context(canvas) {
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(!w || !h)return null;
    const ratio=Math.min(window.devicePixelRatio || 1,1.75);
    const width=Math.round(w*ratio),height=Math.round(h*ratio);
    if(canvas.width!==width || canvas.height!==height) {canvas.width=width;canvas.height=height;}
    const ctx=canvas.getContext("2d");
    ctx.setTransform(width/w,0,0,height/h,0,0);
    return ctx;
  }
  return {add, sub, mul, dot, cross, unit, along, up, face, box, revolved, cylinder, camera, paint, stroke, context};
})();
