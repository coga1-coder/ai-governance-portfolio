// Illustrative client-only state machine. Not connected to PlayStation or a production data system.
(function(root){
  function initial(){return {minor:false, telemetryTraining:false, personalization:false};}
  function update(previous, field, checked) {
    const next={...previous};
    if(!["minor","telemetryTraining","personalization"].includes(field)) throw new Error("Unknown purpose");
    next[field]=Boolean(checked);
    if(next.minor){next.telemetryTraining=false;}
    return next;
  }
  function eligible(state){return !state.minor && state.telemetryTraining === true;}
  function denyAll(state){return {...state,telemetryTraining:false,personalization:false};}
  const api={initial,update,eligible,denyAll};
  if(typeof module!=="undefined" && module.exports) module.exports=api;
  else root.ConsentDemo=api;
})(typeof globalThis!=="undefined"?globalThis:this);
