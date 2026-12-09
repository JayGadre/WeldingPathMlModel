(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const routes = ["simulation","results","calculations"];
  const symbols = {
    play:'<path d="m7 4 10 6-10 6Z" fill="currentColor" stroke="none"/>',
    pause:'<path d="M7 5v10m6-10v10" stroke-width="3"/>',
    reset:'<path d="M4 8a6.3 6.3 0 1 1 .6 5M4 4v4h4"/>',
    sliders:'<path d="M3 5h6m4 0h4M3 10h1m4 0h9M3 15h8m4 0h2"/><circle cx="11" cy="5" r="2"/><circle cx="6" cy="10" r="2"/><circle cx="13" cy="15" r="2"/>',
    straight:'<path d="M2 13 18 7M2 8l4-1m3-1 4-1m3-1 2-.5"/>',
    curve:'<path d="M2 15c6-.5 7-10 16-10M2 11c6-.5 7-10 16-10" transform="translate(0 2)"/>',
    pulse:'<path d="M1 11h4l3-7 4 12 3-6h4"/>',
    download:'<path d="M10 2v9m-4-4 4 4 4-4M3 12v4h14v-4"/>',
    plot:'<path d="M3 3v13h14M5 12c4 1 5-8 11-7"/>'
  };
  function icon(node, key) {
    node.dataset.icon=key;
    node.innerHTML='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+symbols[key]+'</svg>';
  }
  document.querySelectorAll("[data-icon]").forEach(n=>icon(n,n.dataset.icon));

  function initialize() {
    const data=JSON.parse($("run-data").textContent);
    const predictor=WeldPredictor.load(data.model,data.physics);
    const compute=WeldSimulation.prepare(data,predictor);
    const controlIds=Object.keys(WeldSimulation.defaults);
    const units={speed:" mm/s",voltage:" V",current:" A",asymmetry:""};
    const params={...WeldSimulation.defaults};
    let run, phase=0.58, state="preview", activePage, scheduled=0, previousTime=0, hasResults=false;
    const camera={...WeldWorkcell.defaults};
    const finishAt=1;
    const statuses={preview:"Mid-pass preview",running:"Running",paused:"Paused",complete:"Pass complete"};
    const num=(v,d=2)=>v.toFixed(d);
    function tint(control){
      control.style.setProperty("--fill", (100*(Number(control.value)-Number(control.min))/(Number(control.max)-Number(control.min)))+"%");
    }
    function showState(){
      const running=state==="running";
      const label=running?"Pause pass":state==="paused"?"Resume pass":state==="complete"?"Replay pass":"Run simulation";
      $("run").querySelector("span").textContent=label;
      icon($("run").querySelector("i"),running?"pause":state==="complete"?"reset":"play");
      icon($("transport").querySelector("i"),running?"pause":state==="complete"?"reset":"play");
      $("transport").setAttribute("aria-label",label);
      $("state-label").textContent=statuses[state];
    }
    function draw(){
      if(!run || activePage!=="simulation")return;
      const sample=WeldSimulation.samplePass(run,phase);
      $("timeline").value=String(Math.round(1000*phase));tint($("timeline"));
      $("timeline").setAttribute("aria-valuetext",num(phase*run.lengthMm,0)+" millimetres, "+num(phase*run.duration,1)+" seconds");
      $("clock").textContent=num(phase*run.lengthMm,0)+" / "+run.lengthMm+" mm  ·  "+num(phase*run.duration,1)+" / "+num(run.duration,1)+" s";
      $("fixed-error").textContent=num(sample.error.fixed,3)+" mm";
      $("adaptive-error").textContent=num(sample.error.adaptive,3)+" mm";
      $("temp-read").textContent=num(sample.temperatureC,1)+" °C";
      for(const mode of ["fixed","adaptive"])WeldWorkcell.draw($(mode+"-scene"),run,sample,mode,camera);
      WeldGraphics.drawViews(run,sample);
      WeldGraphics.drawErrors($("error-chart"),run,sample);
    }
    const cameraButtons=[...document.querySelectorAll("[data-camera]")];
    function selectCamera(view,reset=false){
      camera.view=view;
      if(reset && view==="orbit"){camera.yaw=WeldWorkcell.defaults.yaw;camera.elevation=WeldWorkcell.defaults.elevation;}
      cameraButtons.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.camera===view)));
    }
    cameraButtons.forEach(button=>button.addEventListener("click",()=>{selectCamera(button.dataset.camera,true);draw();}));
    $("display-scale").addEventListener("change",()=>{camera.magnification=Number($("display-scale").value);draw();});
    function rotate(dx,dy){
      selectCamera("orbit");camera.yaw+=dx;
      camera.elevation=WeldSimulation.clamp(camera.elevation+dy,.08,1.41);draw();
    }
    for(const name of ["fixed-scene","adaptive-scene"]){
      const canvas=$(name); let drag=null;
      canvas.addEventListener("pointerdown",e=>{
        if(e.button!==0)return;
        drag={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);
      });
      canvas.addEventListener("pointermove",e=>{
        if(!drag || e.pointerId!==drag.id)return;
        const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
        if(!dx && !dy)return;
        drag.x=e.clientX;drag.y=e.clientY;rotate(-dx*.009,dy*.007);
      });
      canvas.addEventListener("lostpointercapture",()=>{drag=null;});
      canvas.addEventListener("keydown",e=>{
        const axes={ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,.09],ArrowDown:[0,-.09]};
        if(!axes[e.key])return;e.preventDefault();rotate(...axes[e.key]);
      });
    }
    function navigate(){
      const next=location.hash.slice(1);
      const page=routes.includes(next)?next:"simulation";
      if(page!=="simulation" && state==="running") pause();
      activePage=page;
      routes.forEach(key=>{$(key).hidden=key!==page;});
      document.querySelectorAll("[data-page]").forEach(link=>{
        if(link.dataset.page===page)link.setAttribute("aria-current","page");else link.removeAttribute("aria-current");
      });
      if(page==="calculations")updateMethod();
      if(page==="simulation")draw();
      document.title=({simulation:"Weld path comparison",results:"Run results",calculations:"Path calculations"})[page]+" | Weld Path Lab";
      window.scrollTo(0,0);
    }
    function cancelFrame(){cancelAnimationFrame(scheduled);scheduled=0;previousTime=0;}
    function pause(){
      cancelFrame();state="paused";showState();draw();
    }
    function finish(){
      cancelFrame();phase=finishAt;state="complete";draw();showState();
      if(!hasResults){WeldResults.finish(run,predictor);hasResults=true;}
      $("announce").textContent="Weld pass complete. Both final trace images are ready.";
      location.hash="results";
    }
    function step(now){
      if(state!=="running")return;
      if(previousTime && now-previousTime<1000/30){scheduled=requestAnimationFrame(step);return;}
      if(previousTime) phase+=((now-previousTime)/1000)*Number($("rate").value)/run.duration;
      previousTime=now;
      if(phase>=finishAt){finish();return;}
      draw();scheduled=requestAnimationFrame(step);
    }
    function toggle(){
      if(state==="running"){pause();return;}
      if(state==="preview" || state==="complete") phase=0;
      state="running";previousTime=0;showState();draw();scheduled=requestAnimationFrame(step);
    }
    function updateMethod(){
      const control=$("sample");tint(control);
      WeldCalculations.render(run,data,predictor,Number(control.value));
    }
    function applySettings(){
      cancelFrame();state="preview";phase=.58;
      controlIds.forEach(key=>{
        const control=$(key);params[key]=Number(control.value);tint(control);
        let value=key==="speed"?params[key].toFixed(1):String(params[key]);
        if(key==="asymmetry" && params[key]>0)value="+"+value;
        $(key+"-out").textContent=value+units[key];
        control.setAttribute("aria-valuetext",value+units[key]);
      });
      run=compute(params);hasResults=false;
      $("result-empty").hidden=false;$("result-content").hidden=true;
      for(const key of ["fixed","adaptive"]){$(key+"-image").removeAttribute("src");$(key+"-download").removeAttribute("href");}
      $("power-read").textContent=num(run.powerW/1000,3)+" kW";
      $("energy-read").textContent=num(run.energy,1)+" J/mm";$("model-read").textContent=predictor.name;
      showState();draw();if(activePage==="calculations")updateMethod();
    }
    controlIds.forEach(key=>{$(key).value=String(params[key]);$(key).addEventListener("input",applySettings);});
    $("reset").addEventListener("click",()=>{
      controlIds.forEach(key=>{$(key).value=WeldSimulation.defaults[key];});applySettings();
      $("announce").textContent="Default process settings restored.";
    });
    $("run").addEventListener("click",toggle);$("transport").addEventListener("click",toggle);
    $("timeline").addEventListener("input",()=>{
      cancelFrame();phase=Number($("timeline").value)/1000;
      if(phase>=finishAt){finish();return;}
      state="paused";showState();draw();
    });
    $("sample").addEventListener("input",updateMethod);
    WeldResults.bindPreview();
    window.addEventListener("hashchange",navigate);
    window.addEventListener("resize",draw);
    document.addEventListener("visibilitychange",()=>{if(document.hidden && state==="running")pause();});
    applySettings();navigate();
  }
  try{initialize();}catch(error){
    $("fatal").textContent="The simulation could not load its model or thermal data. "+error.message;
    $("fatal").hidden=false;$("run").disabled=true;$("transport").disabled=true;
  }
})();
