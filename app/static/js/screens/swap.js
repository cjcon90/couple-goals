import { useState } from "preact/hooks";
import { html, Pips, plural, Points, To, UnknownPips } from "../bits.js";
import { nextPage, save, state } from "../state.js";

const inOrder = (goals, key) => goals.filter((x) => x.question === key).sort((a, b) => a.id - b.id);

const swapPages = () =>
  state.questions.filter((q) => [...state.theirs, ...state.mine].some((x) => x.question === q.key));

export function Swap({ target }) {
  const pages = swapPages();
  const position = pages.findIndex((q) => q.key === target);
  const question = pages[position];
  const theirs = inOrder(state.theirs, target);
  const mine = inOrder(state.mine, target);
  const left = theirs.filter((x) => !x.points_other).length;
  const following = pages[position + 1];

  return html`<div class="top"><span>${question.title}</span><span>${position + 1} of ${pages.length}</span></div>
    <h2 class="small">${question.text}</h2>
    <section class="band col full bg-them">
      ${theirs.length
        ? html`<p class="band-title">How much do you want ${theirs.length === 1 ? "this" : "these"} for ${state.other.name}?</p>
            <p class="why">Your points add to ${state.other.name}'s. What matters most to you both goes to the top.</p>`
        : html`<p class="band-title">${state.other.name} had nothing for this one.</p>`}
      ${theirs.map((x) => html`<${Theirs} key=${x.id} goal=${x} />`)}
    </section>
    <section class="band col full last bg-me">
      <p class="band-title">${mine.length ? "You" : "You had nothing for this one."}</p>
      ${mine.map(
        (x) => html`<div class="row" key=${x.id}>
          <div class="pair"><h3>${x.text}</h3><small>${x.when}</small></div>
          ${x.points_other
            ? html`<div class="pair"><${Pips} goal=${x} />${x.comment && html`<q class="said">${x.comment}</q>`}</div>`
            : html`<small>No points from ${state.other.name} yet.</small>`}
        </div>`,
      )}
      ${left
        ? html`<button class="btn end" disabled>${plural(left, "goal")} left to give points</button>`
        : html`<${To} class="btn end" href=${following ? `/swap/${following.key}` : nextPage("swap")}>Next<//>`}
    </section>`;
}

Swap.exists = (key) => swapPages().some((q) => q.key === key);

function Theirs({ goal }) {
  const [given, setGiven] = useState(goal.points_other);
  const give = async (points) => {
    setGiven(points);
    if (!(await save(`/rate/${goal.id}`, { points }))) setGiven(goal.points_other);
  };
  const say = (e) => save(`/comment/${goal.id}`, { comment: e.target.value });
  return html`<div class="row">
    <div class="pair"><h3>${goal.text}</h3><small>${goal.when}</small></div>
    <div class="pair wrap"><${Points} look="mine" value=${given} onPick=${give} />
      ${goal.total ? html`<${Pips} goal=${goal} />` : html`<${UnknownPips} />`}</div>
    <input class="comment" maxlength="140" defaultValue=${goal.comment} placeholder="Say something"
      aria-label="Comment on ${goal.text}" autocomplete="off" enterkeyhint="done"
      onChange=${say} onKeyDown=${(e) => e.key === "Enter" && e.target.blur()} />
  </div>`;
}
