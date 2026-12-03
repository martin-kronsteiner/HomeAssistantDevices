/* One self-contained Home Assistant dashboard card. No frontend packages. */
const WORDS = {
  de: { main: "Hauptschalter", white: "Weiß Schalter", ring: "Ring Schalter",
    settings: "Einstellungen", temp: "Farbtemperatur", hue: "Farbe",
    sat: "Sättigung", brightness: "Helligkeit", on: "Ein", off: "Aus",
    missing: "Entität nicht gefunden", title: "Deckenleuchte" },
  en: { main: "Main power", white: "White switch", ring: "Ring switch",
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
  ".row { display:flex; align-items:center; gap:12px; min-height:46px; padding:8px; }",
  ".icon { display:grid; place-items:center; width:36px; height:36px; flex:none; border-radius:50%; background:var(--secondary-background-color); }",
  ".icon ha-icon { width:21px; height:21px; }",
  ".label { flex:1; min-width:0; font-weight:500; }",
  ".state { display:block; font-size:12px; font-weight:400; color:var(--secondary-text-color); }",
  ".power { border:0; border-radius:12px; min-width:98px; height:36px; background:var(--secondary-background-color); color:var(--primary-text-color); cursor:pointer; }",
  ".power[aria-pressed=true] { background:var(--primary-color); color:var(--text-primary-color,white); }",
  ".power:disabled,.preset:disabled { opacity:.5; cursor:default; }",
  ".section { border-top:1px solid var(--divider-color); }",
  ".expand { display:flex; align-items:center; width:100%; padding:11px 8px; border:0; background:none; color:inherit; font:inherit; cursor:pointer; text-align:left; }",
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
  _switch(parent, entity, label, icon, domain, t, detail) {
    const state = this._state(entity);
    const row = this._el("div", "row");
    const badge = this._el("span", "icon");
    const glyph = this._el("ha-icon");
    glyph.setAttribute("icon", icon);
    badge.append(glyph);
    const text = this._el("span", "label", label);
    const status = !this._available(state) ? t.missing : state.state === "on" ? t.on : t.off;
    text.append(this._el("span", "state", state?.state === "on" && detail ? detail(state) || status : status));
    const button = this._el("button", "power", "⏻");
    button.type = "button";
    button.setAttribute("aria-label", label);
    button.setAttribute("aria-pressed", String(state?.state === "on"));
    button.disabled = !this._available(state);
    button.addEventListener("click", () => this._call(domain,
      state.state === "on" ? "turn_off" : "turn_on", entity));
    row.append(badge, text, button);
    parent.append(row);
  }
  _slider(parent, label, value, min, max, unit, cls, change) {
    const wrap = this._el("div", "control");
    const head = this._el("div", "control-head");
    const output = this._el("output", "", Math.round(value) + unit);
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
    this._color = "#ededed";
    const min = state.attributes.min_color_temp_kelvin || 2700;
    const max = state.attributes.max_color_temp_kelvin || 6500;
    this._slider(parent, t.temp, state.attributes.color_temp_kelvin || min,
      min, max, " K", "temp", value => this._call("light", "turn_on", entity,
        { color_temp_kelvin: value }));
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
      white ? "mdi:ceiling-light" : "mdi:circle-outline", "light", t,
      state => white && state.attributes.color_temp_kelvin ?
        Math.round(state.attributes.color_temp_kelvin) + " K" : state.attributes.brightness ?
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
    if (this._config.title) card.append(this._el("div", "row", this._config.title));
    this._switch(card, this._config.main_entity, t.main, "mdi:ceiling-light", "switch", t);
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
