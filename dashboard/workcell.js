/* Articulated rail-mounted robot, steel workpiece and four views of one 3D scene. */
const WeldWorkcell = (() => {
  const G=WorkcellGeometry;
  const material=(r,g,b,shine=0,gloss=18)=>({color:[r,g,b],shine,gloss});
  const steel=material(139,163,169,55), steelEdge=material(83,105,113,40);
  const graphite=material(49,66,76,44), rubber=material(28,37,40,14);
  const alloy=material(184,200,201,69), orange=material(239,135,45,51);
  const darkOrange=material(184,88,26,40), copper=material(198,131,75,72);
  const colors={fixed:"#ffac70",adaptive:"#67f2ca",target:"#effafd"};
  const defaults={view:"orbit",yaw:-1.70,elevation:.51,magnification:16};
  const bufferCache=new WeakMap();

  function bed() {
    const parts=[];
    G.box(parts,[150,19,-29],[350,163,13],graphite);
    G.box(parts,[150,18,-20],[340,154,6],steelEdge);
    for(const y of [-49,-22,5,32,59,86])G.box(parts,[150,y,-16.8],[335,3,1.5],rubber);
    for(const x of [18,282])G.box(parts,[x,0,-13.5],[16,91,7],graphite);
    G.box(parts,[150,0,-5],[300,86,10],steel);
    // Front and rear linear guides support the travelling carriage behind the joint.
    for(const y of [58,86]){
      G.box(parts,[150,y,-11],[333,8,10],graphite);
      G.box(parts,[150,y,-5.1],[333,6,3],alloy);
    }
    for(const x of [5,295])for(const y of [-34,34]){
      G.box(parts,[x,y,2.6],[18,8,5.2],graphite);
      G.box(parts,[x,y,5.6],[13,6,1.8],steelEdge);
      G.cylinder(parts,[x,y,6.5],[x,y,8.6],3.1,alloy,6);
    }
    return parts;
  }
  const fixture=bed();

  function paintBackground(ctx,w,h,cam) {
    const gradient=ctx.createLinearGradient(0,0,0,h);
    gradient.addColorStop(0,"#142730");gradient.addColorStop(.60,"#253e47");gradient.addColorStop(1,"#30494e");
    ctx.fillStyle=gradient;ctx.fillRect(0,0,w,h);
    for(let i=-380;i<=700;i+=38)G.stroke(ctx,[cam.project([i,-350,-41]),cam.project([i,380,-41])],"#385057",.7);
    for(let i=-350;i<=380;i+=38)G.stroke(ctx,[cam.project([-390,i,-41]),cam.project([700,i,-41])],"#385057",.7);
    if(cam.eye[2]>.03){
      const shadow=[[-23,-59,-40],[327,-59,-40],[327,106,-40],[-23,106,-40]].map(cam.project);
      ctx.save();ctx.shadowColor="#06131bc4";ctx.shadowBlur=12;ctx.fillStyle="#11262cc9";
      ctx.beginPath();shadow.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fill();ctx.restore();
    }
    G.paint(ctx,fixture,cam);
    if(cam.eye[2]>.035){
      for(let i=0;i<14;i++){
        const y=-40+i*6;
        G.stroke(ctx,[cam.project([10,y,.05]),cam.project([290,y,.05])],i%3?"#9dafad69":"#c4ceca65",.55);
      }
    }
  }
  function background(canvas,ctx,cam,settings) {
    const key=[canvas.width,canvas.height,settings.view,settings.yaw,settings.elevation].join("/");
    let cache=bufferCache.get(canvas);
    if(!cache || cache.key!==key) {
      const buffer=document.createElement("canvas");
      buffer.width=canvas.width;buffer.height=canvas.height;
      const b=buffer.getContext("2d");
      b.setTransform(canvas.width/canvas.clientWidth,0,0,canvas.height/canvas.clientHeight,0,0);
      paintBackground(b,canvas.clientWidth,canvas.clientHeight,cam);
      cache={key,buffer};bufferCache.set(canvas,cache);
    }
    ctx.drawImage(cache.buffer,0,0,canvas.clientWidth,canvas.clientHeight);
  }

  function robot(tip) {
    const parts=[], x=Math.max(5,tip[0]-42);
    G.box(parts,[x,72,-1],[40,41,7],graphite);
    G.box(parts,[x,72,3],[35,33,3],alloy);
    G.revolved(parts,[x,72,4.5],[x,72,21],[[0,16],[.18,17],[.28,14],[.78,13],[1,10]],darkOrange,16);
    G.cylinder(parts,[x,72,13],[x,72,15.6],14,graphite,16);
    const shoulder=[x,72,26], wrist=G.add(tip,[-13,5,31]);
    const chord=G.sub(wrist,shoulder), length=Math.hypot(...chord), direction=G.unit(chord);
    const pole=[55,0,64];
    const bend=G.unit(G.sub(pole,G.mul(direction,G.dot(pole,direction))));
    const l1=80,l2=72, reach=(l1*l1-l2*l2+length*length)/(2*length);
    const elbow=G.add(G.add(shoulder,G.mul(direction,reach)),G.mul(bend,Math.sqrt(Math.max(0,l1*l1-reach*reach))));
    const hinge=G.unit(G.cross(direction,bend));
    function joint(point,radius,width) {
      const start=G.add(point,G.mul(hinge,-width/2)), end=G.add(point,G.mul(hinge,width/2));
      G.cylinder(parts,start,end,radius,graphite,15);
      for(const sign of [-1,1]){
        const a=G.add(point,G.mul(hinge,sign*width/2)), b=G.add(a,G.mul(hinge,sign*1.1));
        G.cylinder(parts,a,b,radius*.78,alloy,15);
        G.cylinder(parts,b,G.add(b,G.mul(hinge,sign*.8)),radius*.37,graphite,8);
      }
    }
    G.revolved(parts,shoulder,elbow,[[.03,8],[.14,10],[.72,7.5],[.90,9],[.99,8]],orange,10);
    G.revolved(parts,elbow,wrist,[[.02,8],[.18,9],[.69,6],[.90,5.5],[.98,5]],orange,10);
    // An external dress cable and its two collars follow the articulated links.
    const cableA=G.add(shoulder,G.add(G.mul(hinge,-9),[0,1,4]));
    const cableB=G.add(elbow,G.add(G.mul(hinge,-9),[0,2,8]));
    const cableC=G.add(wrist,G.add(G.mul(hinge,-5),[0,0,2]));
    G.cylinder(parts,cableA,cableB,1.5,rubber,6);G.cylinder(parts,cableB,cableC,1.5,rubber,6);
    joint(shoulder,9,20);joint(elbow,8.4,18);joint(wrist,5.5,11);
    const barrel=G.add(tip,[-5,2,12]), nozzle=G.add(tip,[-1.1,.35,3.2]);
    G.revolved(parts,wrist,barrel,[[0,4.6],[.18,5],[.75,4.1],[1,3.4]],graphite,12);
    G.cylinder(parts,G.along(wrist,barrel,.65),G.along(wrist,barrel,.80),4.4,alloy,12);
    G.revolved(parts,barrel,nozzle,[[0,3.1],[.22,3.5],[.80,2.3],[1,1.55]],copper,12);
    G.cylinder(parts,nozzle,tip,.62,alloy,8);
    return parts;
  }

  function dot(ctx,p,r,fill,edge) {
    ctx.beginPath();ctx.arc(p[0],p[1],r,0,2*Math.PI);
    if(fill){ctx.fillStyle=fill;ctx.fill();}
    if(edge){ctx.strokeStyle=edge;ctx.lineWidth=1.4;ctx.stroke();}
  }
  function glow(ctx,p,r,strength) {
    const g=ctx.createRadialGradient(p[0],p[1],0,p[0],p[1],r);
    g.addColorStop(0,"rgba(255,223,155,"+strength+")");
    g.addColorStop(.22,"rgba(255,160,81,"+strength*.69+")");g.addColorStop(1,"rgba(238,117,49,0)");
    ctx.fillStyle=g;ctx.fillRect(p[0]-r,p[1]-r,r*2,r*2);
  }
  function draw(canvas,run,sample,mode,settings) {
    const ctx=G.context(canvas);if(!ctx)return;
    const cam=G.camera(canvas.clientWidth,canvas.clientHeight,settings.view,settings.yaw,settings.elevation);
    background(canvas,ctx,cam,settings);
    const factor=settings.magnification;
    const point=(x,offset)=>[x,offset.yMm*factor,offset.zMm*factor];
    const tip=point(sample.x,sample[mode]), goal=point(sample.x,sample.target);
    const tipScreen=cam.project(tip),goalScreen=cam.project(goal);
    const history=[], ahead=[], trace=[];
    for(let i=0;i<run.distance.length;i++){
      if(i<=sample.index){
        history.push(cam.project(point(run.distance[i],run.actual[i])));
        trace.push(cam.project(point(run.distance[i],run[mode][i])));
      }else{
        ahead.push(cam.project(point(run.distance[i],sample.field[i])));
      }
    }
    history.push(goalScreen);ahead.unshift(goalScreen);trace.push(tipScreen);
    G.stroke(ctx,[cam.project([0,0,0]),cam.project([run.lengthMm,0,0])],"#42585f",2);
    const active=sample.phase>0 && sample.phase<1;
    if(active)glow(ctx,cam.project([sample.x,0,0]),16*cam.scale,Math.min(.70,(sample.temperatureC-run.settings.ambient_c)/420));
    G.stroke(ctx,trace,"#24363b",4.7);G.stroke(ctx,trace,colors[mode],3);
    for(const path of [history,ahead]){
      G.stroke(ctx,path,"#243940",3.4,[6,4]);G.stroke(ctx,path,colors.target,1.6,[6,4]);
    }
    G.paint(ctx,robot(tip),cam);
    G.stroke(ctx,[tipScreen,goalScreen],"#09262c",2.8);
    G.stroke(ctx,[tipScreen,goalScreen],"#e2f4f4",1.2,[2,2]);
    dot(ctx,goalScreen,4.1,null,"#effcfe");
    if(active)glow(ctx,tipScreen,8,.68);
    dot(ctx,tipScreen,2.7,colors[mode],"#203e45");
    drawAxes(ctx,cam,canvas.clientWidth,canvas.clientHeight);
  }
  function drawAxes(ctx,cam,w,h) {
    const origin=[w-37,h-25],length=16;
    for(const [label,axis,color] of [["X",[1,0,0],"#ffd4a9"],["Y",[0,1,0],"#abefd9"],["Z",[0,0,1],"#c5e5ff"]]){
      const dx=G.dot(axis,cam.right),dy=-G.dot(axis,cam.vertical);
      if(Math.hypot(dx,dy)<.2)continue;
      G.stroke(ctx,[origin,[origin[0]+dx*length,origin[1]+dy*length]],color,1.4);
      ctx.fillStyle=color;ctx.font="bold 10px Consolas,monospace";ctx.textAlign="center";
      ctx.fillText(label,origin[0]+dx*(length+6),origin[1]+dy*(length+6)+3);
    }
  }
  return {draw,defaults};
})();
