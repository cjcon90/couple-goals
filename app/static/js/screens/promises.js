import { useEffect, useRef, useState } from "preact/hooks";
import { Act, calm, Hold, html, plural, Text, Who } from "../bits.js";
import { Picture } from "../pictures.js";
import { chime } from "../sound.js";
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
  const [made, setMade] = useState(false);
  const make = () => save("/promises", { promises }, "/");
  const promise = async () => {
    setMade(true);
    navigator.vibrate?.(30);
    chime(3);
    if (!calm.matches) await new Promise((done) => setTimeout(done, 1100));
    if (!(await make())) setMade(false);
  };

  return html`<h2>${state.theirs.length ? `Which of ${name}'s goals will you help with?` : `${name} has no goals to help with`}</h2>
    <p class="nudge">${state.theirs.length
      ? "Pick up to three and say what you'll do."
      : "So there's nothing to do here."}</p>
    ${state.help.length > 0 &&
    html`<div class="quote">
      <small>${state.questions.find((q) => q.help).text}</small>
      ${state.help.map((x) => html`<b>${x.text}</b>`)}
    </div>`}
    ${state.theirs.map((x) => {
      const on = x.id in promises;
      return html`<div class="box option" key=${x.id}>
        <button type="button" role="checkbox" aria-checked=${on} disabled=${full && !on} onClick=${() => toggle(x.id)}>
          <i></i><${Picture} of=${x.question} shape="square" /><b>${x.text}</b>
        </button>
        ${on &&
        html`<label class="promise ${made ? "bg-both" : ""}"><${Who} of=${state.me.id} /><span>I'll</span>
          <${PromiseText} value=${promises[x.id]} onText=${(text) => setPromises({ ...promises, [x.id]: text })} />
        </label>`}
      </div>`;
    })}
    ${picked
      ? html`<${Hold} disabled=${unfinished || made} onAct=${promise}>Hold to make ${plural(picked, "promise")}<//>`
      : html`<${Act} class="btn end" onAct=${make}>Make no promises<//>`}`;
}

function PromiseText(props) {
  const box = useRef(null);
  useEffect(() => {
    if (!props.value) box.current.focus();
  }, []);
  return html`<${Text} boxRef=${box} autocapitalize="none" ...${props} />`;
}
