/* One self-contained Home Assistant dashboard card. No frontend packages. */
const WORDS = {
  de: { main: "Hauptschalter", white: "Weiß", ring: "Ring",
    settings: "Einstellungen", temp: "Farbtemperatur", hue: "Farbe",
    sat: "Sättigung", brightness: "Helligkeit", on: "Ein", off: "Aus",
    missing: "Entität nicht gefunden", title: "Deckenleuchte" },
  en: { main: "Main power", white: "White", ring: "Ring",
    settings: "Settings", temp: "Color temperature", hue: "Color",
    sat: "Saturation", brightness: "Brightness", on: "On", off: "Off",
    missing: "Entity not found", title: "Ceiling light" },
};
const WHITE = [[2700, "#ffae58"], [3600, "#ffd2a5"], [4500, "#fff4dc"],
  [5500, "#dfedff"], [6500, "#a5ceff"]];
const COLORS = [[0, "#ff0000", "Rot", "Red"], [30, "#ff8000", "Orange", "Orange"],
  [60, "#ffff00", "Gelb", "Yellow"], [120, "#00ff00", "Grün", "Green"],
  [180, "#00ffff", "Cyan", "Cyan"], [240, "#0000ff", "Blau", "Blue"],
  [270, "#8000ff", "Violett", "Violet"], [300, "#ff00ff", "Magenta", "Magenta"]];
const CSS = [
  ":host { display:block; min-width:0; }",
  "ha-card { padding:12px; box-sizing:border-box; overflow:hidden; color:var(--primary-text-color); }",
  ".heading { margin:4px 8px 18px; font-size:24px; line-height:32px; font-weight:400; }",
  ".row { display:flex; align-items:center; gap:12px; min-height:46px; padding:8px; }",
  ".icon { display:grid; place-items:center; width:36px; height:36px; flex:none; border-radius:50%; background:var(--secondary-background-color); }",
  ".row.is-on .icon { background:color-mix(in srgb,var(--power-accent) 22%,var(--secondary-background-color)); }",
  ".icon ha-icon { display:block; width:24px; height:24px; --mdc-icon-size:24px; }",
  ".row.is-on .icon ha-icon { color:var(--power-accent); }",
  ".label { flex:1; min-width:0; font-weight:500; }",
  ".state { display:block; font-size:12px; font-weight:400; color:var(--secondary-text-color); }",
  ".power { display:flex; align-items:stretch; width:clamp(98px,42%,212px); height:36px; padding:0; border:0; border-radius:12px; overflow:hidden; background:var(--secondary-background-color); cursor:pointer; flex:none; }",
  ".power[aria-pressed=true] { background:color-mix(in srgb,var(--power-accent) 23%,var(--secondary-background-color)); }",
  ".power-knob { display:grid; place-items:center; width:50%; height:100%; background:var(--disabled-text-color); color:white; }",
  ".power[aria-pressed=true] .power-knob { margin-left:auto; background:var(--power-accent); }",
  ".power-knob ha-icon { display:block; width:24px; height:24px; --mdc-icon-size:24px; }",
  ".role-main .power[aria-pressed=true] .power-knob ha-icon,.role-white .power[aria-pressed=true] .power-knob ha-icon { color:#242424; }",
  ".power:disabled,.preset:disabled { opacity:.5; cursor:default; }",
  ".section { border-top:1px solid var(--divider-color); }",
  ".expand { display:flex; align-items:center; width:100%; padding:11px 8px; border:0; background:none; color:inherit; font:inherit; cursor:pointer; text-align:left; }",
  ".expand[aria-expanded=true] { border-bottom:1px solid var(--divider-color); }",
  ".expand:hover { background:var(--secondary-background-color); }",
  ".expand ha-icon { margin-left:auto; width:20px; height:20px; }",
  ".detail { padding:4px 8px 14px; }",
  ".control { margin:8px 0 16px; }",
  ".control-head { display:flex; justify-content:space-between; gap:8px; margin-bottom:8px; }",
  ".control output { color:var(--secondary-text-color); font-variant-numeric:tabular-nums; }",
  "input[type=range] { appearance:none; width:100%; margin:0; height:36px; border:0; border-radius:12px; cursor:pointer; background:linear-gradient(to right,#444,var(--primary-color)); }",
  "input[type=range]::-webkit-slider-thumb { appearance:none; width:13px; height:30px; border:3px solid white; border-radius:8px; background:#666; box-shadow:0 0 2px #333; }",
  "input[type=range]::-moz-range-thumb { width:9px; height:26px; border:3px solid white; border-radius:8px; background:#666; box-shadow:0 0 2px #333; }",
  "input.temp { background:linear-gradient(to right,#ffae58 0%,#ffdfb9 30%,#fffaf3 52%,#dcecff 75%,#a5ceff 100%); }",
  "input.hue { background:linear-gradient(to right,#ff0000,#ff8000,#ffff00,#00ff00,#00ffff,#0000ff,#8000ff,#ff00ff,#ff0000); }",
  "input.saturation { background:linear-gradient(to right,#fff,hsl(var(--ring-hue) 100% 50%)); }",
  "input.brightness { background:linear-gradient(to right,#303030,var(--light-color)); }",
  ".presets { display:grid; gap:6px; margin-top:6px; }",
  ".white-presets { grid-template-columns:repeat(5,minmax(0,1fr)); }",
  ".ring-presets { grid-template-columns:repeat(8,minmax(0,1fr)); }",
  ".preset { height:42px; min-width:0; padding:0 2px; border:1px solid rgba(0,0,0,.1); border-radius:10px; color:#242424; font:inherit; font-size:12px; cursor:pointer; }",
  ".ring-presets .preset { font-size:0; }",
  ".message { padding:8px; color:var(--error-color); }",
  "button:focus-visible,input:focus-visible { outline:2px solid var(--primary-color); outline-offset:2px; }",
  "@media (max-width:370px) { ha-card { padding:8px; } .presets { gap:3px; } .preset { font-size:10px; } }",
].join("\n");

class CeilingLightControlCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._open = { white: false, ring: false };
    this._config = {};
  }
  setConfig(config) {
    for (const [field, prefix] of [["main_entity", "switch."],
      ["white_entity", "light."], ["ring_entity", "light."]]) {
      if (config[field] && !config[field].startsWith(prefix))
        throw new Error(field + " must be a " + prefix + " entity");
    }
    this._config = { ...config };
    this._render();
  }
  set hass(hass) {
    this._hass = hass;
    const signature = JSON.stringify([hass.language,
      ...["main_entity", "white_entity", "ring_entity"].map(key => {
        const state = hass.states[this._config[key]];
        return state && [state.state, state.attributes.brightness,
          state.attributes.color_temp_kelvin, state.attributes.hs_color,
          state.attributes.min_color_temp_kelvin, state.attributes.max_color_temp_kelvin];
      })]);
    if (signature !== this._signature) {
      this._signature = signature;
      this._render();
    }
  }
  static getStubConfig() { return {}; }
  static getConfigForm() {
    const lang = document.documentElement.lang?.startsWith("de") ? "de" : "en";
    const t = WORDS[lang];
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "main_entity", required: true, selector: { entity: { filter: { domain: "switch" } } } },
        { name: "white_entity", required: true, selector: { entity: { filter: { domain: "light" } } } },
        { name: "ring_entity", required: true, selector: { entity: { filter: { domain: "light" } } } },
      ],
      computeLabel: field => ({ title: t.title, main_entity: t.main,
        white_entity: t.white, ring_entity: t.ring })[field.name],
    };
  }
  getCardSize() { return 3 + (this._open.white ? 4 : 0) + (this._open.ring ? 5 : 0); }
  getGridOptions() { return { columns: 12, min_columns: 6, rows: "auto" }; }
  _el(tag, cls, value) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (value !== undefined) node.textContent = value;
    return node;
  }
  _state(entity) { return this._hass.states[entity]; }
  _available(state) { return state && state.state !== "unknown" && state.state !== "unavailable"; }
  _call(domain, action, entity, extra = {}) {
    this._hass.callService(domain, action, { entity_id: entity, ...extra }).catch(error => {
      this._error = String(error);
      this._render();
    });
  }
  _temperatureColor(kelvin) {
    const value = Number(kelvin) || WHITE[0][0];
    const upper = WHITE.findIndex(([limit]) => value <= limit);
    if (upper === -1) return WHITE[WHITE.length - 1][1];
    if (upper <= 0) return WHITE[0][1];
    const lower = WHITE[upper - 1];
    const high = WHITE[upper];
    const ratio = (value - lower[0]) / (high[0] - lower[0]);
    const channel = index => Math.round(parseInt(lower[1].slice(index, index + 2), 16) * (1 - ratio)
      + parseInt(high[1].slice(index, index + 2), 16) * ratio);
    return "#" + [1, 3, 5].map(index => channel(index).toString(16).padStart(2, "0")).join("");
  }
  _displayKelvin(value) {
    const kelvin = Number(value);
    const preset = WHITE.find(([target]) => Math.abs(kelvin - target) <= 1.5);
    return preset ? preset[0] : Math.round(kelvin);
  }
  _switchColor(state, role) {
    if (role === "main")
      return "var(--state-switch-active-color,var(--amber-color,#ffbe00))";
    if (role === "white")
      return this._temperatureColor(state?.attributes.color_temp_kelvin);
    const [hue, saturation] = state?.attributes.hs_color || [0, 100];
    return "hsl(" + hue + " " + saturation + "% 50%)";
  }
  _switch(parent, entity, label, icon, domain, role, t, detail) {
    const state = this._state(entity);
    const row = this._el("div", "row role-" + role + (state?.state === "on" ? " is-on" : ""));
    row.style.setProperty("--power-accent", this._switchColor(state, role));
    const badge = this._el("span", "icon");
    const glyph = this._el("ha-icon");
    glyph.setAttribute("icon", icon);
    badge.append(glyph);
    const text = this._el("span", "label", label);
    const status = !this._available(state) ? t.missing : state.state === "on" ? t.on : t.off;
    text.append(this._el("span", "state", state?.state === "on" && detail ? detail(state) || status : status));
    const button = this._el("button", "power");
    button.type = "button";
    button.setAttribute("aria-label", label);
    button.setAttribute("aria-pressed", String(state?.state === "on"));
    button.disabled = !this._available(state);
    const knob = this._el("span", "power-knob");
    const powerIcon = this._el("ha-icon");
    powerIcon.setAttribute("icon", "mdi:power");
    knob.append(powerIcon);
    button.append(knob);
    button.addEventListener("click", () => this._call(domain,
      state.state === "on" ? "turn_off" : "turn_on", entity));
    row.append(badge, text, button);
    parent.append(row);
  }
  _slider(parent, label, value, min, max, unit, cls, change, displayValue = Math.round) {
    const wrap = this._el("div", "control");
    const head = this._el("div", "control-head");
    const output = this._el("output", "", displayValue(value) + unit);
    head.append(this._el("span", "", label), output);
    const input = this._el("input", cls);
    input.type = "range";
    input.min = String(min);
    input.max = String(max);
    input.step = "1";
    input.value = String(Math.max(min, Math.min(max, value)));
    input.setAttribute("aria-label", label);
    input.addEventListener("input", () => { output.textContent = input.value + unit; });
    input.addEventListener("change", () => change(Number(input.value)));
    if (cls === "brightness") input.style.setProperty("--light-color", this._color || "#ededed");
    if (cls === "saturation") input.style.setProperty("--ring-hue", String(this._ringHue || 0));
    wrap.append(head, input);
    parent.append(wrap);
  }
  _brightness(parent, entity, state, t) {
    const value = Math.max(1, Math.round((state.attributes.brightness || 0) * 100 / 255));
    this._slider(parent, t.brightness, value, 1, 100, " %", "brightness",
      pct => this._call("light", "turn_on", entity, { brightness_pct: pct }));
  }
  _white(parent, entity, state, t) {
    this._color = this._temperatureColor(state.attributes.color_temp_kelvin);
    const min = state.attributes.min_color_temp_kelvin || 2700;
    const max = state.attributes.max_color_temp_kelvin || 6500;
    this._slider(parent, t.temp, state.attributes.color_temp_kelvin || min,
      min, max, " K", "temp", value => this._call("light", "turn_on", entity,
        { color_temp_kelvin: value }), value => this._displayKelvin(value));
    this._brightness(parent, entity, state, t);
    const presets = this._el("div", "presets white-presets");
    for (const [kelvin, color] of WHITE) {
      const button = this._el("button", "preset", kelvin + " K");
      button.type = "button";
      button.style.backgroundColor = color;
      button.disabled = kelvin < min || kelvin > max;
      button.addEventListener("click", () => this._call("light", "turn_on", entity,
        { color_temp_kelvin: kelvin }));
      presets.append(button);
    }
    parent.append(presets);
  }
  _ring(parent, entity, state, t, lang) {
    const [hue, saturation] = state.attributes.hs_color || [0, 100];
    this._ringHue = hue;
    this._color = "hsl(" + hue + " 100% 50%)";
    this._slider(parent, t.hue, hue, 0, 360, "°", "hue",
      value => this._call("light", "turn_on", entity, { hs_color: [value, saturation] }));
    this._slider(parent, t.sat, saturation, 0, 100, " %", "saturation",
      value => this._call("light", "turn_on", entity, { hs_color: [hue, value] }));
    this._brightness(parent, entity, state, t);
    const presets = this._el("div", "presets ring-presets");
    for (const [h, color, de, en] of COLORS) {
      const button = this._el("button", "preset");
      button.type = "button";
      button.style.backgroundColor = color;
      button.setAttribute("aria-label", lang === "de" ? de : en);
      button.title = lang === "de" ? de : en;
      button.addEventListener("click", () => this._call("light", "turn_on", entity,
        { hs_color: [h, 100] }));
      presets.append(button);
    }
    parent.append(presets);
  }
  _section(card, key, entity, t, lang) {
    const section = this._el("div", "section");
    const white = key === "white";
    this._switch(section, entity, white ? t.white : t.ring,
      white ? "mdi:ceiling-light" : "mdi:circle-outline", "light", key, t,
      state => white && state.attributes.color_temp_kelvin ?
        this._displayKelvin(state.attributes.color_temp_kelvin) + " K" : state.attributes.brightness ?
          Math.round(state.attributes.brightness * 100 / 255) + " %" : null);
    const expand = this._el("button", "expand", t.settings);
    expand.type = "button";
    expand.setAttribute("aria-label", (white ? t.white : t.ring) + ": " + t.settings);
    expand.setAttribute("aria-expanded", String(this._open[key]));
    const chevron = this._el("ha-icon");
    chevron.setAttribute("icon", this._open[key] ? "mdi:chevron-up" : "mdi:chevron-down");
    expand.append(chevron);
    expand.addEventListener("click", () => { this._open[key] = !this._open[key]; this._render(); });
    section.append(expand);
    if (this._open[key]) {
      const detail = this._el("div", "detail");
      const state = this._state(entity);
      if (!this._available(state)) detail.append(this._el("div", "message", t.missing));
      else if (white) this._white(detail, entity, state, t);
      else this._ring(detail, entity, state, t, lang);
      section.append(detail);
    }
    card.append(section);
  }
  _render() {
    if (!this._hass) return;
    const lang = this._hass.language?.startsWith("de") ? "de" : "en";
    const t = WORDS[lang];
    this.shadowRoot.replaceChildren(this._el("style", "", CSS));
    const card = this._el("ha-card");
    this.shadowRoot.append(card);
    if (this._config.title) card.append(this._el("div", "heading", this._config.title));
    this._switch(card, this._config.main_entity, t.main, "mdi:ceiling-light", "switch", "main", t);
    this._section(card, "white", this._config.white_entity, t, lang);
    this._section(card, "ring", this._config.ring_entity, t, lang);
    if (this._error) card.append(this._el("div", "message", this._error));
  }
}
if (!customElements.get("ceiling-light-control-card")) {
  customElements.define("ceiling-light-control-card", CeilingLightControlCard);
}
window.customCards = window.customCards || [];
if (!window.customCards.some(card => card.type === "ceiling-light-control-card")) {
  const lang = document.documentElement.lang?.startsWith("de") ? "de" : "en";
  window.customCards.push({ type: "ceiling-light-control-card", name: "Ceiling Light Control",
    description: WORDS[lang].title, preview: true });
}

/* Stateless RF desk light card. Kept in the existing HACS entry point. */
(() => {
  const fields = [
    ['power_entity', 'Hauptschalter', 'Power', 'mdi:desk-lamp', 'mdi:power'],
    ['brightness_entity', 'Helligkeit', 'Brightness', 'mdi:brightness-6', 'mdi:brightness-6'],
    ['temperature_entity', 'Farbtemperatur', 'Color temperature', 'mdi:palette', 'mdi:palette'],
    ['eco_entity', 'Eco', 'Eco', 'mdi:leaf', 'mdi:leaf'],
    ['mode_entity', 'Mode', 'Mode', 'mdi:tune-variant', 'mdi:tune-variant'],
    ['timer_entity', 'Timer', 'Timer', 'mdi:timer-outline', 'mdi:timer-outline'],
  ];
  const german = language => language?.startsWith('de');
  const styles = CSS + `
    .impulse { display:grid; place-items:center; width:clamp(98px,42%,212px);
      height:36px; border:0; border-radius:12px; padding:0; flex:none;
      color:var(--primary-text-color); background:var(--secondary-background-color); cursor:pointer; }
    .impulse ha-icon { width:24px; height:24px; --mdc-icon-size:24px; }
    .impulse:hover:not(:disabled) { background:color-mix(in srgb,var(--primary-text-color) 12%,var(--secondary-background-color)); }
    .impulse:active:not(:disabled) { background:var(--primary-color); }
    .impulse:disabled { opacity:.5; cursor:default; }
    .detail { padding:0; }
  `;
  class DeskLightControlCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({mode:'open'});
      this._config = {};
      this._open = false;
      this._busy = false;
      this._error = '';
    }
    setConfig(config) {
      for (const [field] of fields) {
        if (config[field] && (typeof config[field] !== 'string' || !/^script\.[a-z0-9_]+$/.test(config[field])))
          throw new Error(field + ' must be a script entity');
      }
      this._config = {...config};
      this._signature = undefined;
      this._error = '';
      this._render();
    }
    set hass(hass) {
      this._hass = hass;
      const signature = JSON.stringify([hass.language, ...fields.map(([field]) => this._available(this._config[field]))]);
      if (signature !== this._signature) {
        this._signature = signature;
        this._render();
      }
    }
    static getStubConfig() { return {}; }
    static getConfigForm() {
      const de = german(document.documentElement.lang);
      return {
        schema: [{name:'title', selector:{text:{}}}, ...fields.map(([name]) => ({name, required:true, selector:{entity:{filter:{domain:'script'}}}}))],
        computeLabel: field => field.name === 'title' ? (de ? 'Titel' : 'Title') : fields.find(([name]) => name === field.name)?.[de ? 1 : 2],
      };
    }
    getCardSize() { return this._open ? 7 : 2; }
    getGridOptions() { return {columns:12,min_columns:6,rows:'auto'}; }
    _el(tag, cls, value) {
      const el = document.createElement(tag);
      if (cls) el.className = cls;
      if (value !== undefined) el.textContent = value;
      return el;
    }
    _icon(name) {
      const icon = this._el('ha-icon');
      icon.setAttribute('icon',name);
      return icon;
    }
    _available(entity) {
      const state = this._hass?.states?.[entity];
      return Boolean(state && !['unknown','unavailable'].includes(state.state));
    }
    async _send(entity) {
      if (this._busy || !this._available(entity)) return;
      this._busy = true;
      this._error = '';
      this._render();
      try {
        await this._hass.callService('script','turn_on',{entity_id:entity});
      } catch (error) {
        this._error = String(error);
      } finally {
        this._busy = false;
        this._render();
      }
    }
    _row(parent, field, de) {
      const [key, deLabel, enLabel, glyph, action] = field;
      const label = de ? deLabel : enLabel;
      const entity = this._config[key];
      const row = this._el('div','row');
      const badge = this._el('span','icon');
      badge.append(this._icon(glyph));
      const text = this._el('span','label',label);
      if (!this._available(entity)) text.append(this._el('span','state',de ? 'Entität nicht verfügbar' : 'Entity unavailable'));
      const button = this._el('button','impulse');
      button.type = 'button';
      button.setAttribute('aria-label',label);
      button.disabled = this._busy || !this._available(entity);
      button.append(this._icon(action));
      button.addEventListener('click',() => this._send(entity));
      row.append(badge,text,button);
      parent.append(row);
    }
    _render() {
      if (!this._hass) return;
      const de = german(this._hass.language);
      const card = this._el('ha-card');
      this.shadowRoot.replaceChildren(this._el('style','',styles),card);
      card.append(this._el('div','heading',this._config.title || (de ? 'Schreibtischlampe' : 'Desk light')));
      this._row(card,fields[0],de);
      const section = this._el('div','section');
      const expand = this._el('button','expand',de ? 'Einstellungen' : 'Settings');
      expand.type = 'button';
      expand.setAttribute('aria-expanded',String(this._open));
      expand.append(this._icon(this._open ? 'mdi:chevron-up' : 'mdi:chevron-down'));
      expand.addEventListener('click',() => { this._open = !this._open; this._render(); });
      section.append(expand);
      if (this._open) {
        const detail = this._el('div','detail');
        for (const field of fields.slice(1)) this._row(detail,field,de);
        section.append(detail);
      }
      card.append(section);
      if (this._error) {
        const message = this._el('div','message',this._error);
        message.setAttribute('role','alert');
        card.append(message);
      }
    }
  }
  if (!customElements.get('desk-light-control-card')) customElements.define('desk-light-control-card',DeskLightControlCard);
  window.customCards = window.customCards || [];
  if (!window.customCards.some(card => card.type === 'desk-light-control-card'))
    window.customCards.push({type:'desk-light-control-card',name:'Desk Light Control',description:'Stateless RF command buttons',preview:true});
})();
