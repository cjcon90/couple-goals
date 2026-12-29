import { useEffect, useRef, useState } from "preact/hooks";
import { Act, html, Pips, plural, Text } from "../bits.js";
import { save, state } from "../state.js";

export function Promises() {
  const [promises, setPromises] = useState(
    Object.fromEntries(state.theirs.filter((x) => x.promise).map((x) => [x.id, x.promise])),
  );
  const { name } = state.other;
  const picked = Object.keys(promises).length;
  const full = picked >= state.max_promises;
  const unfinished = Object.values(promises).some((text) => !text.trim());

  const toggle = (id) => {
    const { [id]: had, ...rest } = promises;
    setPromises(had === undefined ? { ...promises, [id]: "" } : rest);
  };
  const make = () => save("/promises", { promises }, "/");

  return html`<h2>${state.theirs.length ? `Which of ${name}'s goals will you help with?` : `${name} has no goals to help with`}</h2>
    <p class="nudge">${state.theirs.length
      ? "Pick up to three and say what you'll do."
      : "Suspicious, but it makes this step quick."}</p>
    ${state.help.length > 0 &&
    html`<div class="quote">
      <small>${state.questions.find((q) => q.help).text}</small>
      ${state.help.map((x) => html`<b>${x.text}</b>`)}
    </div>`}
    ${state.theirs.map((x) => {
      const on = x.id in promises;
      return html`<div class="option ${x.text.length > 24 ? "long" : ""}" key=${x.id}>
        <button type="button" role="checkbox" aria-checked=${on} disabled=${full && !on} onClick=${() => toggle(x.id)}>
          <i></i><b>${x.text}</b><${Pips} goal=${x} />
        </button>
        ${on &&
        html`<label class="promise bg-me"><small>I promise to</small>
          <${PromiseText} value=${promises[x.id]} onText=${(text) => setPromises({ ...promises, [x.id]: text })} />
        </label>`}
      </div>`;
    })}
    <${Act} class="btn end" disabled=${unfinished} onAct=${make}>
      ${picked ? `Make ${plural(picked, "promise")}` : "Make no promises"}
    <//>`;
}

function PromiseText(props) {
  const box = useRef(null);
  useEffect(() => {
    if (!props.value) box.current.focus();
  }, []);
  return html`<${Text} boxRef=${box} ...${props} />`;
}
Promises.background = () => "bg-them";
