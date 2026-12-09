/* Each PNG is self-contained and uses identical axes across the two policies. */
const WeldResults = (() => {
  function traceImage(run, mode, modelName, section) {
    const canvas = document.createElement("canvas");
    canvas.width=1200; canvas.height=1332;
    const c=canvas.getContext("2d");c.scale(2,2);
    const ink="#203b42",muted="#516a72",line="#d2dfe1",color=mode==="fixed"?"#aa4e24":"#007763";
    function text(value,x,y,size=12,fill=muted,bold=false,align="left"){
      c.font=`${bold?650:450} ${size}px "Segoe UI",Arial,sans-serif`;c.fillStyle=fill;c.textAlign=align;c.fillText(value,x,y);
    }
    function stroke(points,style,width=1,dash=[]){
      c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
      c.strokeStyle=style;c.lineWidth=width;c.setLineDash(dash);c.lineJoin="round";c.stroke();c.setLineDash([]);
    }
    c.fillStyle="#f9fcfb";c.fillRect(0,0,600,666);
    c.fillStyle="#16383c";c.fillRect(0,0,600,5);
    const name=mode==="fixed"?"Without correction":"With model correction";
    text(name,22,39,23,ink,true);
    const p=run.params;
    text(`${p.voltage} V   ·   ${p.current} A   ·   ${p.speed} mm/s   ·   Asymmetry ${p.asymmetry}`,23,62,13);
    text(mode==="fixed"?"Programmed straight-line path":modelName,23,81);
    stroke([[23,101],[48,101]],"#344f58",2.3,[5,3]);text("Target seam",55,105,12,ink);
    stroke([[158,101],[183,101]],color,2.4);text("Robot trace",190,105,12,ink);
    for(const [field,name,top] of [["yMm","Top view  ·  lateral offset Y (mm)",123],["zMm","Side view  ·  height Z (mm)",275]]){
      const curves=[run.actual,run.fixed,run.adaptive];
      const max=Math.max(.15,...curves.flatMap(path=>path.map(pt=>pt[field])));
      const min=Math.min(-.08,...curves.flatMap(path=>path.map(pt=>pt[field])));
      const lo=Math.floor((min-.03)*10)/10, hi=Math.ceil((max+.03)*10)/10;
      const x=i=>52+522*i/(run.distance.length-1), y=v=>top+117-92*(v-lo)/(hi-lo);
      text(name,22,top+8,14,ink,true);
      for(const v of [lo,0,hi]){stroke([[52,y(v)],[574,y(v)]],line,.8,[3,3]);text(v.toFixed(1),44,y(v)+4,12,muted,false,"right");}
      for(const [path,style,width,dash] of [[run[mode],color,3.1,[]],[run.actual,"#344f58",1.9,[5,3]]]){
        stroke(path.map((pt,i)=>[x(i),y(pt[field])]),style,width,dash);
      }
      for(let i=0;i<=4;i++)text(String(i*75),52+522*i/4,top+133,12,muted,false,"center");
    }
    text("Travel along the seam (mm)",313,432,12,muted,false,"center");
    // The same section, bounds and millimetre scale are used in both end views.
    text("End view  ·  lateral Y and height Z (mm)",22,458,14,ink,true);
    const points=[run.actual[section],run.fixed[section],run.adaptive[section]];
    const minY=Math.min(0,...points.map(p=>p.yMm))-.22, maxY=Math.max(0,...points.map(p=>p.yMm))+.22;
    const minZ=Math.min(0,...points.map(p=>p.zMm))-.20, maxZ=Math.max(0,...points.map(p=>p.zMm))+.20;
    const scale=Math.min(206/(maxY-minY),91/(maxZ-minZ));
    const X=y=>152+(y-(minY+maxY)/2)*scale, Y=z=>526-(z-(minZ+maxZ)/2)*scale;
    stroke([[X(minY),Y(0)],[X(maxY),Y(0)]],line);stroke([[X(0),Y(minZ)],[X(0),Y(maxZ)]],line);
    text("Y",X(maxY)+11,Y(0)+4);text("Z",X(0)-4,Y(maxZ)-4);
    const xy=p=>[X(p.yMm),Y(p.zMm)];
    const tool=xy(run[mode][section]),goal=xy(run.actual[section]);
    stroke([tool,goal],color,1.5,[3,2]);
    c.fillStyle=color;c.fillRect(tool[0]-3,tool[1]-3,6,6);
    c.beginPath();c.arc(goal[0],goal[1],5,0,2*Math.PI);c.strokeStyle=ink;c.lineWidth=1.6;c.stroke();
    const scaleBar=Math.max(.05,Math.floor(42/scale*20)/20);
    const bar=scaleBar*scale;
    stroke([[32,580],[32+bar,580]],ink,2);text(scaleBar+" mm",32+bar+6,584,11);
    text("Largest fixed-path gap",294,496,14,ink,true);
    text("Cross-section at x = "+run.distance[section].toFixed(0)+" mm",294,518,13);
    text("Ring = target     Square = tool",294,541,12);
    text("Tool-to-seam gap  "+run.error[mode][section].toFixed(3)+" mm",294,565,13,ink,true);
    const summary=WeldSimulation.summary(run)[mode];
    stroke([[22,602],[578,602]],line);text(`Mean error  ${summary.mean.toFixed(3)} mm`,23,627,14,ink,true);
    text(`Maximum error  ${summary.max.toFixed(3)} mm`,305,627,14,ink,true);
    text("Simulated pass  ·  101 time-matched waypoints  ·  300 mm seam",23,649,12);
    return canvas.toDataURL("image/png");
  }
  function finish(run, predictor) {
    const summary=WeldSimulation.summary(run);
    const stats=document.getElementById("result-stats");stats.replaceChildren();
    const rows=[["Fixed mean error",summary.fixed.mean.toFixed(3)+" mm"],
      ["Corrected mean error",summary.adaptive.mean.toFixed(3)+" mm"],
      [summary.gain>=0?"Mean error reduction":"Mean error increase",summary.gain===null?"—":Math.abs(summary.gain).toFixed(1)+"%"]];
    for(const [key,value] of rows){
      const section=document.createElement("div");section.className="card result-stat";
      const label=document.createElement("span"),number=document.createElement("strong");
      label.textContent=key;number.textContent=value;section.append(label,number);stats.append(section);
    }
    document.getElementById("result-settings").textContent=
      `${run.params.voltage} V  ·  ${run.params.current} A  ·  ${run.params.speed} mm/s  ·  Fixture asymmetry ${run.params.asymmetry}  ·  ${predictor.name}`;
    const table=document.getElementById("result-table");table.replaceChildren();
    const section=run.error.fixed.indexOf(summary.fixed.max);
    for(const [key,label] of [["fixed","Without correction"],["adaptive","With model correction"]]){
      const uri=traceImage(run,key,predictor.name,section);
      document.getElementById(key+"-image").src=uri;
      const line=key==="fixed"?"The orange line is the programmed straight path.":"The green line is the robot’s model-corrected path.";
      document.getElementById(key+"-caption").textContent=line+" The dashed line is the heated target seam. "+
        "Across "+run.distance.length+" waypoints their average gap is "+summary[key].mean.toFixed(3)+
        " mm and the largest is "+summary[key].max.toFixed(3)+" mm.";
      const save=document.getElementById(key+"-download");
      save.href=uri;save.download=`weld-${key}-${run.params.voltage}V-${run.params.current}A-${run.params.speed}mms-a${run.params.asymmetry}.png`;
      save.setAttribute("aria-label","Save PNG for "+label.toLowerCase());
      const row=table.insertRow();
      for(const value of [label,summary[key].mean.toFixed(3)+" mm",summary[key].max.toFixed(3)+" mm",run.distance.length]){
        row.insertCell().textContent=value;
      }
    }
    document.getElementById("result-empty").hidden=true;document.getElementById("result-content").hidden=false;
  }
  function bindPreview(){
    const dialog=document.getElementById("trace-dialog"), enlarged=document.getElementById("large-trace");
    for(const [key,title] of [["fixed","Without correction"],["adaptive","With model correction"]]){
      document.getElementById(key+"-expand").addEventListener("click",()=>{
        const source=document.getElementById(key+"-image");
        if(!source.hasAttribute("src"))return;
        enlarged.src=source.src;enlarged.alt=source.alt;
        document.getElementById("trace-title").textContent=title;dialog.showModal();
        dialog.scrollTop=0;
      });
    }
    document.getElementById("close-trace").addEventListener("click",()=>dialog.close());
    dialog.addEventListener("close",()=>enlarged.removeAttribute("src"));
  }
  return {finish,bindPreview};
})();
