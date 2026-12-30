import { Act, html, Nine, To, useNews } from "../bits.js";
import { nextPage, save, state } from "../state.js";

const STEPS = [
  ["answer", "Answer the questions"],
  ["swap", "Swap answers"],
  ["imin", "Say what you're in for"],
  ["promises", "Make some promises"],
  ["settle", "Settle it, side by side"],
];

const greeting = (now) =>
  [
    "You both answer the same questions. You'll see each other's answers once you've both finished.",
    "You've both finished. Time to swap answers.",
    `Now the things ${state.other?.name} wants to do with you.`,
    `Now pick what you'll help ${state.other?.name} with.`,
    "Do this last step together, on either phone.",
  ][now];

const answered = () => state.answers.map((x) => x.question);

export function Start() {
  const [step] = state.step;
  useNews(step === "settle"); // the other person may be settling it on their phone
  if (step === "waiting") return html`<${Waiting} />`;
  const now = STEPS.findIndex(([key]) => key === step);
  return html`<div class="top"><h1>${state.year}</h1><${To} href="/settings">Settings<//></div>
    <p class="lead">${greeting(now)}</p>
    ${step === "answer"
      ? html`<${Nine} questions=${state.questions} coloured=${answered()} href=${(q) => `/answer/${q.key}`} />`
      : html`<ol class="steps">
          ${STEPS.map(
            ([, title], i) => html`<li class=${i < now ? "past" : i === now ? "now" : ""}
              aria-current=${i === now ? "step" : null}><i></i>${title}</li>`,
          )}
        </ol>`}
    ${!state.other &&
    html`<p class="note">Your invite is still waiting to be used. <a href="/invite">See the code</a></p>`}
    <${To} class="btn end" href=${nextPage(step)}>${now || state.answered.length || state.answers.length ? "Carry on" : "Start"}<//>`;
}

function Waiting() {
  useNews();
  const answering = !state.mine;
  const change = () => save("/reopen", {}, () => nextPage("answer"), "back");
  return html`${!state.other
      ? html`<h1>You're done</h1>
          <p class="lead">Nobody has used your invite yet.</p>
          <a class="btn" href="/invite">See the invite</a>`
      : html`<h1>You're done. ${state.other.name} isn't.</h1>
          <p class="lead">
            ${answering
              ? `You'll both see everything at the same time, once ${state.other.name} has finished.`
              : `Once ${state.other.name} has caught up, you settle the last few things side by side.`}
          </p>`}
    <${Nine} questions=${state.questions} coloured=${answered()} />
    ${answering
      ? html`<${Act} class="btn hollow end" onAct=${change}>Change my answers<//>`
      : html`<${To} class="btn hollow end" href="/promises" back>Change my promises<//>`}`;
}
