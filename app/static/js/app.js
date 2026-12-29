import { render } from "preact";
import { html } from "./bits.js";
import { start, state, trouble } from "./state.js";
import { Answer } from "./screens/answer.js";
import { ImIn } from "./screens/imin.js";
import { Add, Change, Plan } from "./screens/plan.js";
import { Promises } from "./screens/promises.js";
import { Settle } from "./screens/settle.js";
import { Start } from "./screens/start.js";
import { Swap } from "./screens/swap.js";

const SCREENS = { answer: Answer, swap: Swap, imin: ImIn, promises: Promises, settle: Settle };
const AFTER = { plan: Plan, add: Add, goal: Change };
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const root = document.getElementById("app");

/** Which screen the address asks for, or the start page if that isn't open yet. */
function screen() {
  const [, name, target] = location.pathname.split("/");
  const settled = state.step[0] === "plan";
  const locked = name === "answer" ? state.mine : !state.mine;
  const over = settled && name !== "imin";
  const Screen = (settled && AFTER[name]) || (!locked && !over && SCREENS[name]);
  if (Screen && (Screen.exists?.(target) ?? true)) return [Screen, target];
  return settled ? [Plan] : [Start];
}

function update() {
  const [Screen, target] = screen();
  const key = `${Screen.name} ${location.pathname}${location.search}`;
  document.body.className = `is-${state.me.id} ${Screen.background?.(target) ?? ""}`;
  render(
    html`<main class="col" key=${key}><${Screen} target=${target} /></main>
      ${trouble && html`<p class="trouble" role="alert">${trouble}</p>`}`,
    root,
  );
}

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
