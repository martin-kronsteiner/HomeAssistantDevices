/* Audio Light Sync dashboard card. No frontend packages or build step. */
const TEXT = {
  en: {
    title: "Music ring", enabled: "On / off", settings: "Settings",
    picker: "Music sync with color selection and collapsible settings",
    editorTitle: "Title (optional)", editorEntity: "Music sync switch (optional)",
    editorEntityHelp: "Choose a switch when you have more than one Audio Light Sync device.",
    thresholds: "Bass thresholds", appearance: "Colors and brightness",
    noise_milli: "Noise floor", peak_milli: "Minimum bass level",
    trigger_percent: "Pulse above AGC", release_percent: "Rest below AGC",
    agc_seconds: "AGC decay", pulse_hold_seconds: "Minimum pulse hold",
    rest_hue: "Rest color", rest_brightness: "Rest brightness",
    pulse_hue: "Pulse color", pulse_brightness: "Pulse brightness",
    missing: "Audio Light Sync entities were not found. Add the integration first.",
    unavailable: "Unavailable", error: "Could not save setting", custom: "Custom",
    colors: ["Red", "Orange", "Yellow", "Lime", "Green", "Turquoise",
      "Cyan", "Sky blue", "Blue", "Violet", "Magenta", "Pink"],
  },
  de: {
    title: "Musikring", enabled: "Ein / Aus", settings: "Einstellungen",
    picker: "Musikring mit Farbauswahl und aufklappbaren Einstellungen",
    editorTitle: "Titel (optional)", editorEntity: "Musiksynchronisation (optional)",
    editorEntityHelp: "Bei mehreren Audio-Light-Sync-Geräten den passenden Schalter wählen.",
    thresholds: "Bassschwellen", appearance: "Farben und Helligkeit",
    noise_milli: "Rauschgrenze", peak_milli: "Bass-Mindestpegel",
    trigger_percent: "Impuls ab AGC", release_percent: "Ruhe unter AGC",
    agc_seconds: "AGC-Abklingzeit", pulse_hold_seconds: "Impuls-Mindestdauer",
    rest_hue: "Ruhefarbe", rest_brightness: "Ruhe-Helligkeit",
    pulse_hue: "Impulsfarbe", pulse_brightness: "Impuls-Helligkeit",
    missing: "Audio-Light-Sync-Entitäten fehlen. Bitte zuerst die Integration einrichten.",
    unavailable: "Nicht verfügbar", error: "Einstellung konnte nicht gespeichert werden",
    custom: "Eigene Farbe",
    colors: ["Rot", "Orange", "Gelb", "Limette", "Grün", "Türkis",
      "Cyan", "Himmelblau", "Blau", "Violett", "Magenta", "Pink"],
  },
};
const HUES = [0, 30, 60, 90, 120, 165, 180, 210, 240, 270, 300, 330];
const GROUPS = [
  ["thresholds", ["noise_milli", "peak_milli", "trigger_percent",
    "release_percent", "agc_seconds", "pulse_hold_seconds"]],
  ["appearance", ["rest_hue", "rest_brightness", "pulse_hue", "pulse_brightness"]],
];
const CSS = `
  :host { display: block; min-width: 0; }
  ha-card { overflow: hidden; color: var(--primary-text-color); container-type: inline-size; }
  .row { display: flex; align-items: center; gap: 12px; padding: 14px 18px; }
  .top { border-bottom: 1px solid var(--divider-color); }
  .title { flex: 1; min-width: 0; font-size: 24px; font-weight: 400; }
  .power { display: flex; align-items: stretch; width: clamp(98px, 42%, 212px);
    height: 36px; padding: 0; border: 0; border-radius: 12px; overflow: hidden;
    background: var(--secondary-background-color); cursor: pointer; flex: none; }
  .power[aria-pressed=true] { background: color-mix(in srgb,
    var(--power-accent) 23%, var(--secondary-background-color)); }
  .power-knob { display: grid; place-items: center; width: 50%; height: 100%;
    background: var(--disabled-text-color); color: white; }
  .power[aria-pressed=true] .power-knob { margin-left: auto;
    background: var(--power-accent); }
  .power-knob ha-icon { display: block; width: 24px; height: 24px;
    --mdc-icon-size: 24px; }
  .power:disabled { opacity: .5; cursor: default; }
  .expand { width: 100%; color: inherit; background: none; border: 0;
    text-align: left; cursor: pointer; font: inherit; }
  .expand:hover { background: var(--secondary-background-color); }
  .chevron { margin-left: auto; width: 24px; height: 24px;
    color: var(--secondary-text-color); transition: transform .18s ease; }
  .expand[aria-expanded="true"] .chevron { transform: rotate(180deg); }
  .detail { border-top: 1px solid var(--divider-color); padding: 4px 18px 16px; }
  h3 { font-size: 14px; font-weight: 500; margin: 20px 0 8px; }
  .control { display: grid; grid-template-columns: minmax(0, 1fr) minmax(90px, 1fr) auto;
    align-items: center; gap: 9px; min-height: 43px; font-size: 14px; }
  .control label { min-width: 0; overflow-wrap: anywhere; font-weight: 400; }
  .control output { text-align: right; white-space: nowrap; min-width: 42px;
    font-variant-numeric: tabular-nums; }
  input[type=range] { width: 100%; min-width: 0; accent-color: var(--primary-color); cursor: pointer; }
  .color { padding: 8px 0 12px; }
  .color label { display: block; font-size: 14px; font-weight: 400; margin-bottom: 8px; }
  .swatches { display: flex; flex-wrap: wrap; gap: 8px; }
  .swatch { width: 29px; height: 29px; border-radius: 50%; cursor: pointer;
    border: 2px solid var(--card-background-color, var(--ha-card-background, #fff));
    box-shadow: 0 0 0 1px var(--secondary-text-color); }
  .swatch[aria-pressed=true] { box-shadow: 0 0 0 3px var(--primary-color); }
  .swatch:focus-visible, button:focus-visible, input:focus-visible {
    outline: 2px solid var(--primary-color); outline-offset: 3px; }
  .message { padding: 18px; color: var(--secondary-text-color); }
  @container (max-width: 390px) {
    .control { grid-template-columns: minmax(0, 1fr) auto; gap: 5px 8px;
      padding: 6px 0; }
    .control label { grid-column: 1 / -1; }
    .control input { grid-column: 1; grid-row: 2; }
    .control output { grid-column: 2; grid-row: 2; }
    .swatch { width: 27px; height: 27px; }
  }
`;

class AudioLightSyncCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._expanded = false;
    this._config = {};
  }

  setConfig(config) {
    if (config.entity && !config.entity.startsWith("switch.")) {
      throw new Error("entity must be a switch entity");
    }
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const entities = this._entities();
    const signature = JSON.stringify([hass.language, entities,
      ...Object.values(entities || {}).map(id => {
        const state = hass.states[id];
        return state && [state.state, state.attributes.min, state.attributes.max,
          state.attributes.step, state.attributes.unit_of_measurement];
      })]);
    if (signature !== this._signature) {
      this._signature = signature;
      this._render();
    }
  }

  static getStubConfig() { return {}; }
  static getConfigForm() {
    const language = document.documentElement.lang?.startsWith("de") ? "de" : "en";
    const t = TEXT[language];
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "entity", selector: { entity: {
          filter: { integration: "audio_light_sync", domain: "switch" },
        } } },
      ],
      computeLabel: (field) => field.name === "title" ? t.editorTitle : t.editorEntity,
      computeHelper: (field) => field.name === "entity" ? t.editorEntityHelp : undefined,
    };
  }
  getCardSize() { return this._expanded ? 9 : 2; }
  getGridOptions() { return { columns: 9, min_columns: 6, rows: "auto" }; }

  _entities() {
    const registry = Object.values(this._hass.entities || {});
    const matches = registry.filter(e => e.platform === "audio_light_sync");
    const enabled = matches.find(e => e.entity_id === this._config.entity) ||
      matches.find(e => e.translation_key === "enabled" && e.entity_id.startsWith("switch."));
    if (!enabled) return null;
    const sameDevice = matches.filter(e => e.device_id === enabled.device_id);
    return {
      enabled: enabled.entity_id,
      ...Object.fromEntries(sameDevice.filter(e => e.entity_id.startsWith("number."))
        .map(e => [e.translation_key, e.entity_id])),
    };
  }

  _element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  _call(domain, action, data) {
    this._hass.callService(domain, action, data).catch(() => {
      const t = TEXT[this._hass.language?.startsWith("de") ? "de" : "en"];
      this._error = t.error;
      this._render();
    });
  }

  _slider(container, key, entity, t) {
    const state = this._hass.states[entity];
    if (!state) return;
    const row = this._element("div", "control");
    const label = this._element("label", "", t[key]);
    const input = this._element("input");
    input.id = `als-${key}`;
    label.htmlFor = input.id;
    input.type = "range";
    input.min = String(state.attributes.min);
    input.max = String(state.attributes.max);
    input.step = String(state.attributes.step);
    input.value = state.state;
    input.disabled = state.state === "unavailable";
    const output = this._element("output", "", this._format(state));
    input.addEventListener("input", () => {
      output.textContent = `${input.value} ${state.attributes.unit_of_measurement || ""}`.trim();
    });
    input.addEventListener("change", () => this._call("number", "set_value", {
      entity_id: entity, value: Number(input.value),
    }));
    row.append(label, input, output);
    container.append(row);
  }

  _format(state) {
    if (state.state === "unavailable") {
      return TEXT[this._hass.language?.startsWith("de") ? "de" : "en"].unavailable;
    }
    return this._hass.formatEntityState?.(state) ||
      `${state.state} ${state.attributes.unit_of_measurement || ""}`.trim();
  }

  _colors(container, key, entity, t) {
    const state = this._hass.states[entity];
    if (!state) return;
    const section = this._element("div", "color");
    const hue = Number(state.state);
    const label = this._element("label", "", t[key]);
    const chosen = HUES.findIndex(value => value === hue || (value === 0 && hue === 360));
    const preview = this._element("span", "", ` · ${chosen >= 0 ? t.colors[chosen] : t.custom}`);
    preview.style.color = `hsl(${Number.isFinite(hue) ? hue : 0} 100% 50%)`;
    label.append(preview);
    const swatches = this._element("div", "swatches");
    HUES.forEach((value, index) => {
      const button = this._element("button", "swatch");
      button.type = "button";
      button.style.backgroundColor = `hsl(${value} 100% 50%)`;
      button.title = t.colors[index];
      button.setAttribute("aria-label", `${t[key]}: ${t.colors[index]}`);
      button.setAttribute("aria-pressed", String(hue === value || (value === 0 && hue === 360)));
      button.disabled = state.state === "unavailable";
      button.addEventListener("click", () => this._call("number", "set_value", {
        entity_id: entity, value,
      }));
      swatches.append(button);
    });
    section.append(label, swatches);
    container.append(section);
  }

  _render() {
    if (!this._hass) return;
    const t = TEXT[this._hass.language?.startsWith("de") ? "de" : "en"];
    const entities = this._entities();
    const root = this.shadowRoot;
    root.replaceChildren(this._element("style", "", CSS));
    const card = this._element("ha-card");
    root.append(card);
    if (!entities || !this._hass.states[entities.enabled]) {
      card.append(this._element("div", "message", t.missing));
      return;
    }
    const top = this._element("div", "row top");
    top.append(this._element("span", "title", this._config.title || t.title));
    const enabled = this._hass.states[entities.enabled];
    const restHue = Number(this._hass.states[entities.rest_hue]?.state);
    const hue = Number.isFinite(restHue) ? Math.max(0, Math.min(360, restHue)) : 240;
    const power = this._element("button", "power");
    power.type = "button";
    power.style.setProperty("--power-accent", `hsl(${hue} 100% 50%)`);
    power.setAttribute("aria-label", t.enabled);
    power.setAttribute("aria-pressed", String(enabled.state === "on"));
    power.disabled = enabled.state === "unavailable" || enabled.state === "unknown";
    const knob = this._element("span", "power-knob");
    const icon = this._element("ha-icon");
    icon.setAttribute("icon", "mdi:power");
    knob.append(icon);
    power.append(knob);
    power.addEventListener("click", () => this._call("switch", enabled.state === "on" ? "turn_off" : "turn_on", {
      entity_id: entities.enabled,
    }));
    top.append(power);
    card.append(top);
    const expand = this._element("button", "row expand", t.settings);
    expand.type = "button";
    expand.setAttribute("aria-expanded", String(this._expanded));
    const chevron = this._element("ha-icon", "chevron");
    chevron.setAttribute("icon", "mdi:chevron-down");
    expand.append(chevron);
    expand.addEventListener("click", () => {
      this._expanded = !this._expanded;
      this._render();
    });
    card.append(expand);
    if (this._error) card.append(this._element("div", "message", this._error));
    if (!this._expanded) return;
    const detail = this._element("div", "detail");
    for (const [heading, keys] of GROUPS) {
      detail.append(this._element("h3", "", t[heading]));
      for (const key of keys) {
        if (!entities[key]) continue;
        if (key.endsWith("_hue")) this._colors(detail, key, entities[key], t);
        else this._slider(detail, key, entities[key], t);
      }
    }
    card.append(detail);
  }
}

if (!customElements.get("audio-light-sync-card")) {
  customElements.define("audio-light-sync-card", AudioLightSyncCard);
}
window.customCards = window.customCards || [];
if (!window.customCards.some(card => card.type === "audio-light-sync-card")) {
  const language = document.documentElement.lang?.startsWith("de") ? "de" : "en";
  window.customCards.push({
    type: "audio-light-sync-card", name: "Audio Light Sync",
    preview: true,
    description: TEXT[language].picker,
    documentationURL: "https://github.com/martin-kronsteiner/AudioLightSync/blob/main/docs/dashboard-card.de.md",
  });
}
