import { useState } from "preact/hooks";
import { Act, byId, GoalForm, html, plural, Progress, Text, To } from "../bits.js";
import { nextPage, save, state } from "../state.js";

export function Answer({ target }) {
  const position = state.questions.findIndex((q) => q.key === target);
  const question = state.questions[position];
  const answers = state.answers.filter((x) => x.question === target);
  const asked = new URLSearchParams(location.search);
  const editing = byId(answers, asked.get("edit"));
  const writing = !answers.length || editing || asked.has("add");
  const here = `/answer/${target}`;

  const store = (goal) => save(here, { ...goal, id: editing?.id }, here);
  const remove = () => save(`${here}/remove/${editing.id}`, {}, here, "back");
  const finish = () => save(`${here}/next`, {}, () => nextPage("answer"));

  return html`<${Progress} title=${question.title} position=${position + 1} count=${state.questions.length} />
    <h2>${question.text}</h2>
    ${!answers.length && html`<p class="nudge">${question.nudge}</p>`}
    ${writing
      ? html`${question.help
            ? html`<${HelpForm} first=${editing?.text ?? ""} button=${editing ? "Save" : "Add it"} onSave=${store} />`
            : html`<${GoalForm} button=${editing ? "Save" : "Add it"} onSave=${store}
                goal=${editing ? { ...editing, points: editing.points_author } : { who: question.who }} />`}
          ${editing
            ? html`<${Act} class="plain" onAct=${remove}>Remove it<//>`
            : answers.length
              ? html`<${To} class="plain" href=${here} back>Never mind<//>`
              : html`<${Act} class="plain" onAct=${finish}>Nothing for this one<//>`}`
      : html`<ul class="answers">
            ${answers.map((x) => html`<li key=${x.id}><${To} href="${here}?edit=${x.id}">
              <b>${x.text}</b>
              ${!question.help &&
              html`<span class="chips"><span>${x.when}</span>
                <span class=${x.who === "together" ? "bg-both" : ""}>${x.who === "together" ? "Together" : "Just me"}</span>
                <span>${plural(x.points_author, "point")}</span></span>`}
            <//></li>`)}
          </ul>
          <${To} class="add" href="${here}?add">Add another<//>
          ${position + 1 === state.questions.length &&
          state.they_answered &&
          html`<p class="note">${state.other.name} has finished, so this locks your answers too.</p>`}
          <${Act} class="btn end" onAct=${finish}>${position + 1 === state.questions.length ? "Finish" : "Next"}<//>`}
    ${position > 0 &&
    !editing &&
    html`<${To} class="plain" href="/answer/${state.questions[position - 1].key}" back>Back a question<//>`}`;
}
Answer.background = () => "bg-me";
Answer.exists = (key) => state.questions.some((q) => q.key === key);

function HelpForm({ first, onSave, button }) {
  const [text, setText] = useState(first);
  return html`<${Text} class="entry" aria-label="Your answer" value=${text} onText=${setText} />
    <${Act} class="btn end" disabled=${!text.trim()} onAct=${() => onSave({ text })}>${button}<//>`;
}
