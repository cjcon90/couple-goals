import { useState } from "preact/hooks";
import { Act, Card, html, place, Progress, Who } from "../bits.js";
import { Picture } from "../pictures.js";
import { chime, tock } from "../sound.js";
import { save, state } from "../state.js";

const isMine = (goal) => goal.author_id === state.me.id;

function maybe(goal) {
  const { name } = state.other;
  return {
    goal,
    line: isMine(goal) ? `Your idea. ${name} said maybe.` : `${name}'s idea. You said maybe.`,
    field: `maybe-${goal.id}`,
    options: [["in", "In"], ["out", "Out"], ["later", "Ask again in June"]],
  };
}

function turnedDown(goal) {
  const { name } = state.other;
  return {
    goal,
    line: isMine(goal) ? `Your idea. ${name} said no.` : `${name}'s idea. You said no.`,
    field: `keep-${goal.id}`,
    options: [["", "Drop it"], ["yes", `Keep it, just for ${isMine(goal) ? "you" : name}`]],
  };
}

const promised = (goal) => ({
  goal,
  promise: goal.promise,
  field: `decline-${goal.id}`,
  options: [["", "Yes please"], ["yes", "No thanks"]],
});

/** One decision at a time. Nothing is saved until they've all been made. */
export function Settle() {
  const [choices, setChoices] = useState({});
  const [position, setPosition] = useState(0);
  const all = [
    ...state.maybes.map(maybe),
    ...state.turned_down.map(turnedDown),
    ...[...state.mine, ...state.theirs].filter((x) => x.promise).map(promised),
  ].sort((a, b) => place(a.goal) - place(b.goal));
  const finish = () => save("/draft", choices, "/plan");
  const back = position > 0 && html`<button type="button" class="link" onClick=${() => setPosition(position - 1)}>Back</button>`;
  const now = all[position];
  const count = all.length;
  const progress = html`<${Progress} title="Settle it side by side" position=${Math.min(position + 1, count)}
    steps=${all.map((x, i) => [x.goal.question, i < position])}>${back}<//>`;
  if (!now) {
    return html`${count > 0 && progress}
      <h1>${count ? "That's everything" : "Nothing left to settle"}</h1>
      <p class="lead">Next, go over the whole plan together and fix anything that's not right.</p>
      <${Act} class="btn end" onAct=${finish}>See the plan so far<//>`;
  }
  const pick = (choice, i) => () => {
    if (i) tock();
    else chime(2);
    setChoices({ ...choices, [now.field]: choice });
    setPosition(position + 1);
  };
  return html`${progress}
    <div class="deal" key=${now.field}>${now.promise ? html`<${Offer} ...${now} />` : html`<${Idea} ...${now} />`}</div>
    <div class="decide end">
      ${now.options.map(
        ([choice, text], i) => html`<button type="button" class=${["btn", "btn hollow", "plain"][i]}
          onClick=${pick(choice, i)}>${text}</button>`,
      )}
    </div>`;
}

const Idea = ({ goal, line }) =>
  html`<${Picture} of=${goal.question} /><h1>${goal.text}</h1>
    <p class="says"><${Who} of=${goal.author_id} />${line}</p>`;

function Offer({ goal, promise }) {
  const { me, other } = state;
  return html`<p class="says"><${Who} of=${3 - goal.author_id} large />${isMine(goal) ? `${other.name}'s promise to you` : `Your promise to ${other.name}`}</p>
    <h1>I'll ${promise}</h1>
    <${Card} goal=${goal}><small>${goal.when}</small><//>
    <p class="says"><${Who} of=${goal.author_id} />${isMine(goal) ? me.name : other.name}, do you want that?</p>`;
}
