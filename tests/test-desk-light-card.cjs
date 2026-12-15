const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
class Element {
  constructor(tag) { this.tag=tag; this.children=[]; this.attrs={}; this.events={}; this.style={setProperty(){}}; }
  attachShadow(){ this.shadowRoot=new Element('shadow'); }
  append(...children){this.children.push(...children);}
  replaceChildren(...children){this.children=children;}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,v){this.events[k]=v;}
}
const registry=new Map();
const context={HTMLElement:Element,document:{createElement:t=>new Element(t),documentElement:{lang:'de'}},customElements:{get:k=>registry.get(k),define:(k,v)=>registry.set(k,v)},window:{}};
vm.createContext(context);
vm.runInContext(fs.readFileSync(process.argv[2] || path.join(__dirname,'../dist/ceiling-light-control-card.js'),'utf8'),context);
const walk=(e,cls)=>[...(e.className===cls?[e]:[]),...e.children.flatMap(c=>walk(c,cls))];
(async()=>{
  assert.equal(registry.size,2);
  assert.ok(registry.has('ceiling-light-control-card'));
  assert.equal(context.window.customCards.length,2);
  const Card=registry.get('desk-light-control-card');
  const c=new Card();
  const config=Object.fromEntries(['power','brightness','temperature','eco','mode','timer'].map(k=>[k+'_entity','script.'+k]));
  const states=Object.fromEntries(Object.values(config).map(k=>[k,{state:'off'}]));
  const calls=[];
  const hass={language:'de',states,callService:async(...a)=>{calls.push(a);}};
  assert.throws(()=>c.setConfig({power_entity:'switch.foo'}));
  assert.equal(Card.getConfigForm().schema.length,7);
  c.setConfig(config); c.hass=hass;
  const buttons=()=>walk(c.shadowRoot,'impulse');
  assert.equal(buttons().length,1);
  walk(c.shadowRoot,'expand')[0].events.click();
  assert.equal(buttons().length,6);
  for(let i=0;i<6;i++){
    assert.equal(buttons()[i].attrs['aria-pressed'],undefined);
    await buttons()[i].events.click();
    assert.equal(calls[i][0],'script'); assert.equal(calls[i][1],'turn_on');
    assert.equal(calls[i][2].entity_id,Object.values(config)[i]);
  }
  const root=c.shadowRoot.children[1]; states['script.power'].state='on'; c.hass=hass;
  assert.equal(c.shadowRoot.children[1],root);
  states['script.power'].state='unavailable'; c.hass=hass; assert.equal(buttons()[0].disabled,true);
  states['script.power'].state='off'; c.hass=hass;
  let finish; hass.callService=()=>new Promise(r=>{finish=r;});
  const pending=buttons()[0].events.click(); assert.ok(buttons().every(b=>b.disabled));
  await c._send('script.eco'); finish(); await pending; assert.ok(buttons().every(b=>!b.disabled));
  hass.callService=async()=>{throw new Error('test failure');}; await buttons()[0].events.click();
  assert.match(walk(c.shadowRoot,'message')[0].textContent,/test failure/);
  walk(c.shadowRoot,'expand')[0].events.click(); assert.equal(buttons().length,1);
  console.log('DESK CARD QUALIFICATION: PASS');
})().catch(e=>{console.error(e);process.exitCode=1;});
