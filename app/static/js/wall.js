import { render } from "preact";
import { useEffect, useState } from "preact/hooks";
import { ART } from "./art.js";
import { calm, html } from "./html.js";
import { Tile } from "./pictures.js";
import { note, tock } from "./sound.js";

const ALL = Object.keys(ART);
const STRIP = ["travel", "health", "social", "home", "hobbies"];

/** Every picture, colouring in one by one. Tap one to turn it on or off. */
function Wall() {
  const [on, setOn] = useState(calm.matches ? ALL : []);
  useEffect(() => {
    if (!calm.matches) ALL.forEach((key, i) => setTimeout(() => setOn((now) => [...now, key]), 350 + i * 130));
  }, []);
  const flip = (key, i) => {
    const had = on.includes(key);
    if (had) tock();
    else note((i % 5) + 1);
    setOn(had ? on.filter((x) => x !== key) : [...on, key]);
  };
  return ALL.map((key, i) => html`<${Tile} of=${key} on=${on.includes(key)} onClick=${() => flip(key, i)} />`);
}

const [wall, strip] = [document.querySelector(".wall"), document.querySelector(".strip")];
if (wall) render(html`<${Wall} />`, wall);
if (strip) render(STRIP.map((key) => html`<${Tile} of=${key} on />`), strip);
