import { useEffect } from "preact/hooks";
import { Act, html, To } from "../bits.js";
import { nextPage, refresh, save, state } from "../state.js";

const STEPS = [
  ["answer", "Answer the questions"],
  ["swap", "Swap answers"],
  ["imin", "Say what you're in for"],
  ["promises", "Make some promises"],
  ["settle", "Settle it, side by side"],
];

const greeting = (now) =>
  [
    "Same questions, answered separately. No peeking.",
    "You've both finished. Time to see what you're dealing with.",
    `Now the things ${state.other?.name} wants to do with you.`,
    "Nearly there.",
    "Get on the same sofa for this one.",
  ][now];

export function Start() {
  const [step] = state.step;
  if (step === "waiting") return html`<${Waiting} />`;
  const now = STEPS.findIndex(([key]) => key === step);
  const names = [state.me, state.other].filter(Boolean).map((x) => x.name);
  return html`<h1>${state.year}</h1>
    <p class="lead">${names.join(" and ")}. ${greeting(now)}</p>
    <ol class="steps">
      ${STEPS.map(
        ([, title], i) => html`<li class=${i < now ? "past" : i === now ? "now" : ""}
          aria-current=${i === now ? "step" : null}><i></i>${title}</li>`,
      )}
    </ol>
    ${!state.other &&
    html`<p class="note">Your invite link is still waiting to be used. <a href="/invite">See the link</a></p>`}
    <${To} class="btn end" href=${nextPage(step)}>${now || state.answered.length ? "Carry on" : "Start"}<//>`;
}
Start.background = () => "bg-me";

function Waiting() {
  useEffect(() => {
    const timer = setInterval(refresh, 10_000);
    return () => clearInterval(timer);
  }, []);
  const answering = !state.mine;
  const change = () => save("/reopen", {}, () => nextPage("answer"), "back");
  return html`${!state.other
      ? html`<h1>You're done. You're also alone.</h1>
          <p class="lead">Nobody has used your invite link yet.</p>
          <a class="btn" href="/invite">See the invite link</a>`
      : html`<h1>You're done. ${state.other.name} isn't.</h1>
          <p class="lead">
            ${answering
              ? `You'll both see everything at the same time, once ${state.other.name} has finished. Staring at this won't speed it up.`
              : `Once ${state.other.name} has caught up, you settle the last few things side by side.`}
          </p>`}
    ${answering
      ? html`<${Act} class="btn hollow end" onAct=${change}>Change my answers<//>`
      : html`<${To} class="btn hollow end" href="/promises" back>Change my promises<//>`}`;
}
