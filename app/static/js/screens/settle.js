import { useState } from "preact/hooks";
import { Act, Choice, html, Pips, Promised } from "../bits.js";
import { save, state } from "../state.js";

const whose = (x) => (x.author_id === state.me.id ? "your idea" : `${state.other.name}'s idea`);
const authorOf = (x) => (x.author_id === state.me.id ? "you" : state.other.name);

export function Settle() {
  const [choices, setChoices] = useState({});
  const { maybes, turned_down: turnedDown } = state;
  const noWhen = state.ours.filter((x) => x.when_kind === "whenever");
  const promised = [...state.mine, ...state.theirs].filter((x) => x.promise);
  const anything = maybes.length || turnedDown.length || noWhen.length || promised.length;

  const pick = (name, first, options) =>
    html`<${Choice} label="Pick one" options=${options} value=${choices[name] ?? first}
      onPick=${(value) => setChoices({ ...choices, [name]: value })} />`;
  const settle = () => save("/settle", choices, "/plan");

  return html`<h2>${anything ? "Last few things to settle" : "Nothing left to settle"}</h2>
    <p class="nudge">${anything ? "Do this one side by side, on either phone." : "You agree on everything. Enjoy it while it lasts."}</p>
    <${Group} title="The Maybes" goals=${maybes} side=${whose}
      row=${(x) => pick(`maybe-${x.id}`, "later", [["in", "In"], ["out", "Out"], ["later", "Ask again in June"]])} />
    <${Group} title="Not for both of you" goals=${turnedDown} side=${whose}
      row=${(x) => pick(`keep-${x.id}`, "", [["", "Drop it"], ["yes", `Keep it, just for ${authorOf(x)}`]])} />
    <${Group} title="Still need a when" goals=${noWhen} side=${(x) => html`<${Pips} goal=${x} />`}
      row=${(x) => html`<select aria-label="When for ${x.text}" value=${choices[`month-${x.id}`] ?? ""}
        onChange=${(e) => setChoices({ ...choices, [`month-${x.id}`]: e.target.value })}>
        <option value="">Whenever</option>
        ${state.months.map((name, i) => html`<option value=${i + 1}>By ${name}</option>`)}
      </select>`} />
    <${Group} title="Promises" goals=${promised}
      row=${(x) => html`<${Promised} goal=${x} />${pick(`decline-${x.id}`, "", [["", "Yes please"], ["yes", "No thanks"]])}`} />
    <${Act} class="btn end" onAct=${settle}>That's the plan<//>`;
}
Settle.background = () => "bg-both";

function Group({ title, goals, side, row }) {
  if (!goals.length) return null;
  return html`<h3 class="group">${title}</h3>
    ${goals.map(
      (x) => html`<div class="row" key=${x.id}>
        <div class="pair"><h3>${x.text}</h3>${side && html`<small>${side(x)}</small>`}</div>
        ${row(x)}
      </div>`,
    )}`;
}
