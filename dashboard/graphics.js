/* Orthographic measurements project data in millimetres, independently of the model display scale. */
const WeldGraphics = (() => {
  const G=WorkcellGeometry;
  const ink="#203941",muted="#4b646e",grid="#dde7e8";
  const fixed="#ae4d1c",adaptive="#00775f",target="#304b56";
  function text(ctx,value,x,y,align="left") {
    ctx.fillStyle=muted;ctx.textAlign=align;ctx.font="12px 'Segoe UI',Arial,sans-serif";ctx.fillText(value,x,y);
  }
  function mark(ctx,p,color,kind,size=3.6) {
    const [x,y]=p;
    ctx.beginPath();
    if(kind==="target")ctx.arc(x,y,size,0,2*Math.PI);
    else if(kind==="fixed")ctx.rect(x-size*.8,y-size*.8,size*1.6,size*1.6);
    else {ctx.moveTo(x,y-size);ctx.lineTo(x+size,y);ctx.lineTo(x,y+size);ctx.lineTo(x-size,y);ctx.closePath();}
    if(kind!=="target"){ctx.fillStyle=color;ctx.fill();}
    ctx.strokeStyle=kind==="target"?ink:color;ctx.lineWidth=kind==="target"?1.7:1;ctx.stroke();
  }
  const format=v=>Math.abs(v)<.001?"0":Number(v.toFixed(2)).toString();
  function bound(v) {return Math.ceil((v+.065)*4)/4;}
  function ranges(run) {
    if(run===lastRun)return lastRanges;
    const all=[...run.actual,...run.fixed,...run.adaptive];
    const axes={};
    for(const field of ["yMm","zMm"]){
      const values=all.map(a=>a[field]);
      axes[field]=[-bound(Math.max(0,-Math.min(...values))),bound(Math.max(0,...values))];
    }
    lastRun=run;lastRanges=axes;return axes;
  }
  let lastRun,lastRanges;
  function longitudinal(canvas,run,sample,field) {
    const ctx=G.context(canvas);if(!ctx)return;
    const w=canvas.clientWidth,h=canvas.clientHeight,l=39,r=w-13,t=14,b=h-30;
    ctx.clearRect(0,0,w,h);
    const [lo,hi]=ranges(run)[field];
    const X=x=>l+(r-l)*x/run.lengthMm,Y=v=>b-(b-t)*(v-lo)/(hi-lo);
    for(const v of [lo,0,hi]){
      G.stroke(ctx,[[l,Y(v)],[r,Y(v)]],v===0?"#afc0c4":grid,1,v===0?[]:[3,4]);
      text(ctx,format(v),l-5,Y(v)+4,"right");
    }
    for(const x of [0,run.lengthMm/2,run.lengthMm]){
      G.stroke(ctx,[[X(x),t],[X(x),b]],grid,.7,[2,4]);
      text(ctx,x===run.lengthMm?format(x)+" mm":format(x),X(x),h-9,x===run.lengthMm?"right":"center");
    }
    const cursor=X(sample.x);G.stroke(ctx,[[cursor,t],[cursor,b]],"#859ca2",1,[2,3]);
    for(const [key,color] of [["fixed",fixed],["adaptive",adaptive],["actual",target]]){
      const current=key==="actual" ? sample.target : sample[key];
      const pts=run[key].slice(0,sample.index+1).map((p,i)=>[X(run.distance[i]),Y(p[field])]);
      pts.push([cursor,Y(current[field])]);
      G.stroke(ctx,pts,color,key==="actual"?1.7:2.6,key==="actual"?[5,4]:[]);
      mark(ctx,pts[pts.length-1],color,key==="actual"?"target":key,key==="actual"?4.4:3.3);
    }
  }
  function endView(canvas,run,sample) {
    const ctx=G.context(canvas);if(!ctx)return;
    const w=canvas.clientWidth,h=canvas.clientHeight,left=37,right=w-13,top=13,bottom=h-30;
    ctx.clearRect(0,0,w,h);
    const axes=ranges(run), [yMin,yMax]=axes.yMm,[zMin,zMax]=axes.zMm;
    // A millimetre has the same pixel length on both axes in this cross-section.
    const span=Math.min((right-left)/(yMax-yMin),(bottom-top)/(zMax-zMin));
    const X=y=>(left+right)/2+(y-(yMin+yMax)/2)*span;
    const Y=z=>(bottom+top)/2-(z-(zMin+zMax)/2)*span;
    for(const v of [zMin,0,zMax]){
      G.stroke(ctx,[[X(yMin),Y(v)],[X(yMax),Y(v)]],grid,.9,[3,3]);text(ctx,format(v),X(yMin)-5,Y(v)+4,"right");
    }
    for(const v of [yMin,0,yMax]){
      G.stroke(ctx,[[X(v),Y(zMin)],[X(v),Y(zMax)]],grid,.9,[3,3]);text(ctx,format(v),X(v),bottom+17,"center");
    }
    const p=a=>[X(a.yMm),Y(a.zMm)];
    const goal=p(sample.target);
    for(const [key,color] of [["fixed",fixed],["adaptive",adaptive]]){
      G.stroke(ctx,[p(sample[key]),goal],color,1.6,[2,3]);
      mark(ctx,p(sample[key]),color,key,4.4);
    }
    mark(ctx,goal,target,"target",5.7);
  }
  function drawViews(run,sample) {
    longitudinal(document.getElementById("top-projection"),run,sample,"yMm");
    longitudinal(document.getElementById("side-projection"),run,sample,"zMm");
    endView(document.getElementById("end-projection"),run,sample);
    document.getElementById("section-position").textContent="At x = "+sample.x.toFixed(0)+" mm";
  }
  function drawErrors(canvas,run,sample) {
    const ctx=G.context(canvas);if(!ctx)return;
    const w=canvas.clientWidth,h=canvas.clientHeight,l=38,r=w-15,t=10,b=h-27;
    ctx.clearRect(0,0,w,h);
    const hi=Math.max(.1,Math.ceil(Math.max(...run.error.fixed,...run.error.adaptive)*5)/5);
    const X=x=>l+(r-l)*x/run.lengthMm,Y=e=>b-(b-t)*e/hi;
    for(const value of [0,hi/2,hi]){
      G.stroke(ctx,[[l,Y(value)],[r,Y(value)]],grid,.9,[4,4]);
      text(ctx,format(value),l-5,Y(value)+4,"right");
    }
    for(let k=0;k<=4;k++){
      const x=run.lengthMm*k/4;text(ctx,k===4?format(x)+" mm":format(x),X(x),h-6,k===4?"right":"center");
    }
    for(const [key,color] of [["fixed",fixed],["adaptive",adaptive]]){
      const pts=run.error[key].slice(0,sample.index+1).map((e,i)=>[X(run.distance[i]),Y(e)]);
      pts.push([X(sample.x),Y(sample.error[key])]);
      G.stroke(ctx,pts,color,2.4);mark(ctx,pts[pts.length-1],color,key,3);
    }
  }
  return {drawViews,drawErrors};
})();
