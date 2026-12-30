import { useEffect, useState } from "preact/hooks";
import { calm, html, To, Who } from "../bits.js";
import { Tile } from "../pictures.js";
import { chime, note } from "../sound.js";
import { state } from "../state.js";

/** The end of the planning: every question's picture, in colour if there's anything in it. */
export function Year() {
  const goals = [...state.ours, ...state.mine, ...state.theirs];
  const inside = (q) => goals.filter((x) => (q.help ? x.promise : x.question === q.key)).length;
  const last = state.questions.length;
  const [shown, setShown] = useState(calm.matches ? last : 0);
  useEffect(() => {
    if (shown > last) return;
    const timer = setTimeout(
      () => {
        if (shown === last) return chime(3);
        if (inside(state.questions[shown])) note((shown % 5) + 1);
        setShown(shown + 1);
      },
      shown ? 140 : 450,
    );
    return () => clearTimeout(timer);
  }, [shown]);

  return html`<h1 class="name">That's ${state.year}.</h1>
    <p class="split">
      <span><${Who} of="both" />${state.ours.length} together</span>
      <span><${Who} of=${state.me.id} />${state.mine.length}</span>
      <span><${Who} of=${state.other.id} />${state.theirs.length}</span>
    </p>
    <div class="nine counted">
      ${state.questions.map((q, i) => {
        const count = inside(q);
        return html`<div key=${q.key}><div class="picture square"><${Tile} of=${q.key} on=${i < shown && count} /></div>
          <span>${q.help ? "Promises" : q.title}</span><b>${count || ""}</b></div>`;
      })}
    </div>
    <${To} class="btn end" href="/plan">See the plan<//>`;
}
