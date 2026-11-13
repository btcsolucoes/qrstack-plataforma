const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync('apps-script/Code.gs','utf8');
test('reserve stores the original event date and acknowledges a replay without appending twice',()=>{
  const stored=[];let held=false;
  const c=vm.createContext({Date,LockService:{getScriptLock:()=>({waitLock(){assert.equal(held,false);held=true;},releaseLock(){held=false;}})}});
  vm.runInContext(source,c);
  c.getRestaurantBySlug=()=>({id:'rest_amaro'});
  c.getSheet=()=>({getLastRow:()=>stored.length+1,getRange:()=>({createTextFinder:id=>({matchEntireCell(){return this;},useRegularExpression(){return this;},findNext:()=>stored.find(e=>e.id===id)||null})})});
  c.getHeaders=()=>['id'];c.appendObjects=(_name,rows)=>{assert.equal(held,true);stored.push(...rows);};
  const payload={id:'original-event',slug:'amaro',event_type:'dish_observe',timestamp:'2026-11-10T12:00:00Z',observe_seconds:8};
  c.trackEvent(payload);c.trackEvent(payload);
  assert.equal(stored.length,1);assert.equal(stored[0].created_at,new Date(payload.timestamp).toISOString());assert.equal(stored[0].observe_seconds,8);assert.equal(held,false);
});

