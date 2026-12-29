import { h } from "preact";
import { useState } from "preact/hooks";
import htm from "htm";
import { go, state } from "./state.js";

export const html = htm.bind(h);

export const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
export const byId = (goals, id) => goals.find((x) => x.id === Number(id));

const dots = (n, person) => Array.from({ length: n ?? 0 }, () => html`<i class="bg-${person}"></i>`);

export function Pips({ goal }) {
  if (!goal.total) return null;
  return html`<span class="pips" role="img" aria-label=${plural(goal.total, "point")}>
    ${dots(goal.points_author, goal.author_id)}${dots(goal.points_other, 3 - goal.author_id)}
    <b>${goal.total}</b>
  </span>`;
}

/** Holds the place of the total until they've given their points. */
export const UnknownPips = () =>
  html`<span class="pips unknown" aria-hidden="true">${Array.from({ length: 10 }, () => html`<i></i>`)}<b>?</b></span>`;

export function Points({ value, onPick, look = "" }) {
  return html`<div class="points ${look}" role="radiogroup" aria-label="Points, 1 to 5">
    ${[1, 2, 3, 4, 5].map(
      (n) => html`<button type="button" role="radio" aria-checked=${n === value}
        class=${n <= value ? "on" : ""} onClick=${() => onPick(n)}>${n}</button>`,
    )}
  </div>`;
}

export function Choice({ options, value, onPick, look = "choice", label }) {
  return html`<div class=${look} role="radiogroup" aria-label=${label}>
    ${options.map(
      ([key, text, extra]) => html`<button type="button" role="radio" aria-checked=${key === value}
        class="${key === value ? "on" : ""} ${extra ?? ""}" onClick=${() => onPick(key)}>${text}</button>`,
    )}
  </div>`;
}

export function Progress({ title, position, count }) {
  return html`<div class="top"><span>${title}</span><span>${position} of ${count}</span></div>
    <div class="bar"><i style=${{ width: `${(100 * position) / count}%` }}></i></div>`;
}

export function Promised({ goal }) {
  const maker = 3 - goal.author_id;
  const who = maker === state.me.id ? "I promise" : `${state.other.name} promises`;
  return html`<p class="promise bg-${maker}"><small>${who} to</small> ${goal.promise}</p>`;
}

/** A link that changes screen without loading a new page. */
export function To({ href, back, children, ...rest }) {
  const follow = (e) => {
    e.preventDefault();
    go(href, back ? "back" : "forward");
  };
  return html`<a href=${href} onClick=${follow} ...${rest}>${children}</a>`;
}

/** A button that can't be pressed twice while its save is on the way. */
export function Act({ onAct, disabled, children, ...rest }) {
  const [busy, setBusy] = useState(false);
  const press = async () => {
    setBusy(true);
    await onAct();
    setBusy(false);
  };
  return html`<button type="button" disabled=${busy || disabled} onClick=${press} ...${rest}>${children}</button>`;
}

const times = (n) => ({ 1: "Once", 2: "Twice" })[n] ?? `${n} times`;

export function Text({ value, onText, boxRef, ...rest }) {
  return html`<textarea ref=${boxRef} rows="1" maxlength="200" value=${value}
    onInput=${(e) => onText(e.target.value)} ...${rest}></textarea>`;
}

export function When({ goal, set }) {
  const pick = (name) => (e) => set({ [name]: e.target.value });
  return html`<h3 class="ask">When?</h3>
    <${Choice} look="pick" label="When" value=${goal.when_kind} onPick=${(when_kind) => set({ when_kind })}
      options=${[["often", "How often"], ["by", "By a month"], ["whenever", "Whenever"]]} />
    ${goal.when_kind === "often" &&
    html`<div class="extra">
      <select aria-label="How many times" value=${goal.often_n} onChange=${pick("often_n")}>
        ${Array.from({ length: 31 }, (_, i) => html`<option value=${i + 1}>${times(i + 1)}</option>`)}
      </select>
      <span>a</span>
      <select aria-label="Week, month or year" value=${goal.often_unit} onChange=${pick("often_unit")}>
        ${["week", "month", "year"].map((unit) => html`<option value=${unit}>${unit}</option>`)}
      </select>
    </div>`}
    ${goal.when_kind === "by" &&
    html`<div class="extra">
      <span>By</span>
      <select aria-label="Month" value=${goal.by_month} onChange=${pick("by_month")}>
        ${state.months.map((name, i) => html`<option value=${i + 1}>${name}</option>`)}
      </select>
    </div>`}`;
}

/** What a goal form starts with. Blank whens are filled in so the lists have a first choice. */
export const draft = (goal) => ({
  text: "",
  when_kind: "whenever",
  ...goal,
  often_n: goal.often_n ?? 1,
  often_unit: goal.often_unit ?? "week",
  by_month: goal.by_month ?? 6,
});

export function GoalForm({ goal: first, onSave, button }) {
  const [goal, setGoal] = useState(draft(first));
  const set = (change) => setGoal({ ...goal, ...change });
  const ready = goal.text.trim() && goal.points;
  return html`<${Text} class="entry" aria-label="Your answer" value=${goal.text} onText=${(text) => set({ text })} />
    <h3 class="ask">Who's it for?</h3>
    <${Choice} look="pick" label="Who's it for" value=${goal.who} onPick=${(who) => set({ who })}
      options=${[["me", "Just me"], ["together", "Together", "both"]]} />
    <${When} goal=${goal} set=${set} />
    <h3 class="ask">How much do you want it?</h3>
    <${Points} look="large" value=${goal.points} onPick=${(points) => set({ points })} />
    <${Act} class="btn end" disabled=${!ready} onAct=${() => onSave(goal)}>${button}<//>`;
}
