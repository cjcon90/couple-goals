import { render } from "preact";
import { calm, html } from "./bits.js";
import { tock } from "./sound.js";
import { start, state, trouble } from "./state.js";
import { Answer } from "./screens/answer.js";
import { ImIn } from "./screens/imin.js";
import { Add, Change, Combine, Plan } from "./screens/plan.js";
import { Promises } from "./screens/promises.js";
import { Settings } from "./screens/settings.js";
import { Settle } from "./screens/settle.js";
import { Start } from "./screens/start.js";
import { Swap } from "./screens/swap.js";
import { Year } from "./screens/year.js";

const SCREENS = { answer: Answer, swap: Swap, imin: ImIn, promises: Promises, settle: Settle };
const DRAFT = { plan: Plan, goal: Change, combine: Combine };
const AFTER = { ...DRAFT, year: Year, add: Add };
const EITHER = ["imin", "swap"]; // for ideas and goals added once it's settled
const root = document.getElementById("app");

/** Which screen the address asks for, or the start page if that isn't open yet. */
function screen() {
  const [, name, target] = location.pathname.split("/");
  if (name === "settings") return [Settings];
  const [step] = state.step;
  const plan = { draft: DRAFT, plan: AFTER }[step];
  const locked = name === "answer" ? state.mine : !state.mine;
  const over = plan && !(step === "plan" && EITHER.includes(name));
  const Screen = plan?.[name] || (!locked && !over && SCREENS[name]);
  if (Screen && (Screen.exists?.(target) ?? true)) return [Screen, target];
  return plan ? [Plan] : [Start];
}

function update() {
  const [Screen, target] = screen();
  const key = `${Screen.name} ${location.pathname}${location.search}`;
  document.body.className = `is-${state.me.id}`;
  render(
    html`<main class="col" key=${key}><${Screen} target=${target} /></main>
      ${trouble && html`<p class="trouble" role="alert">${trouble}</p>`}`,
    root,
  );
}

// Without this, iPhones never show a button being pressed.
document.addEventListener("touchstart", () => {}, { passive: true });

const PRESSABLE = "a, button, summary";
const DOUBLE_TAP = 400; // milliseconds
let last = { time: -DOUBLE_TAP };

// The second half of a double tap would press whatever has just taken the first button's place.
document.addEventListener(
  "click",
  (e) => {
    if (!e.detail || !e.target.closest(PRESSABLE)) return; // a key press has no detail
    const tap = { time: e.timeStamp, x: e.clientX, y: e.clientY };
    if (tap.time - last.time < DOUBLE_TAP && Math.hypot(tap.x - last.x, tap.y - last.y) < 30) {
      e.preventDefault();
      e.stopPropagation();
    } else last = tap;
  },
  true,
);

// Points play their own notes.
document.addEventListener("click", (e) => e.target.closest(PRESSABLE) && !e.target.closest(".points") && tock());

start((direction) => {
  if (!direction || calm.matches || !document.startViewTransition) {
    update();
    if (direction) scrollTo(0, 0);
    return;
  }
  document.documentElement.dataset.going = direction;
  document.startViewTransition(() => {
    update();
    scrollTo(0, 0);
  });
});
