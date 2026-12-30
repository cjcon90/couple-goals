import { useRef, useState } from "preact/hooks";
import { BothWant, byId, html, place, Progress, To, useNews, WantForThem } from "../bits.js";
import { Picture } from "../pictures.js";
import { note } from "../sound.js";
import { nextPage, save, state } from "../state.js";

const inOrder = (goals) => [...goals].sort((a, b) => place(a) - place(b) || a.id - b.id);

/** One of the other person's goals at a time, then what they gave mine. */
export const Swap = ({ target }) => (target === "yours" ? html`<${Yours} />` : html`<${Theirs} target=${target} />`);
Swap.exists = (target) => (target === "yours" ? state.step[0] !== "plan" : byId(state.theirs, target));

function Theirs({ target }) {
  const goals = inOrder(state.theirs);
  const goal = byId(goals, target);
  const position = goals.indexOf(goal);
  const [given, setGiven] = useState(goal.points_other ?? 0);
  const sent = useRef(given); // may still be on its way
  const added = state.step[0] === "plan"; // a goal they added after the plan was settled

  const give = async (points) => {
    if (points === sent.current) return;
    const first = !sent.current;
    sent.current = points;
    const ok = await save(`/rate/${goal.id}`, { points });
    const saved = byId(state.theirs, target);
    if (ok && first) note(saved.points_author);
    if (!ok && sent.current === points) setGiven((sent.current = saved.points_other ?? 0));
  };
  const say = (e) => save(`/comment/${goal.id}`, { comment: e.target.value });
  const after = goals[position + 1];
  const next = added ? "/plan" : after ? `/swap/${after.id}` : state.mine.length ? "/swap/yours" : nextPage("swap");

  return html`${!added && html`<${Progress} title="${state.other.name}'s goals" position=${position + 1}
      steps=${goals.map((x) => [x.question, x.points_other])} />`}
    <h1 class="goal-name">${goal.text}</h1>
    <p class="nudge">${goal.when}</p>
    <${WantForThem} goal=${goal} value=${given} onPick=${setGiven} onDone=${give} />
    <input class="comment" maxlength="140" defaultValue=${goal.comment} placeholder="Say something"
      aria-label="Comment on ${goal.text}" autocomplete="off" enterkeyhint="done"
      onChange=${say} onKeyDown=${(e) => e.key === "Enter" && e.target.blur()} />
    ${goal.points_other
      ? html`<${To} class="btn end" href=${next}>${added ? "Done" : "Next"}<//>`
      : html`<button class="btn end" disabled>${added ? "Done" : "Next"}</button>`}`;
}

function Yours() {
  useNews();
  const { name } = state.other;
  return html`<h2>What ${name} gave yours</h2>
    <p class="nudge">What matters most to you both goes to the top.</p>
    <div class="answers">
      ${state.mine.map(
        (x) => html`<div class="card" key=${x.id}><${Picture} of=${x.question} shape="square" />
          <div class="about"><h3>${x.text}</h3>
            ${x.points_other ? html`<${BothWant} goal=${x} />` : html`<small>${name} hasn't got to this one yet.</small>`}
            ${x.comment && html`<q class="said">${x.comment}</q>`}</div></div>`,
      )}
    </div>
    <${To} class="btn end" href=${nextPage("swap")}>Next<//>`;
}
