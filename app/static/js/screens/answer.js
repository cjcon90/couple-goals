import { useState } from "preact/hooks";
import { Act, byId, Card, GoalForm, html, Progress, Text, To, Wanted } from "../bits.js";
import { Picture } from "../pictures.js";
import { chime } from "../sound.js";
import { nextPage, save, state } from "../state.js";

let landing = null; // the answer that has just been added

export function Answer({ target }) {
  const position = state.questions.findIndex((q) => q.key === target);
  const question = state.questions[position];
  const answers = state.answers.filter((x) => x.question === target);
  const asked = new URLSearchParams(location.search);
  const editing = byId(answers, asked.get("edit"));
  const writing = !answers.length || editing || asked.has("add");
  const last = state.questions.every((q) => q.key === target || state.answered.includes(q.key));
  const here = `/answer/${target}`;
  const started = (q) => state.answered.includes(q.key) || state.answers.some((x) => x.question === q.key);
  const steps = state.questions.map((q) => [q.key, started(q)]);

  const change = (goal) => save(here, { ...goal, id: editing.id }, here, "back");
  const land = () => {
    landing = state.answers.at(-1).id;
    return here;
  };
  const add = async (goal) => {
    if (!(await save(here, goal, land, null))) return;
    chime(2);
    document.querySelector(".landing")?.scrollIntoView({ block: "center" });
  };
  const store = editing ? change : add;
  const remove = () => save(`${here}/remove/${editing.id}`, {}, here, "back");
  const finish = () => save(`${here}/next`, {}, () => nextPage("answer"));

  const Form = question.help ? HelpForm : GoalForm;
  const first = editing ? { ...editing, points: editing.points_author } : { question: target, who: question.who };
  const locks = last && state.they_answered && html`<p class="note">${state.other.name} has finished, so this locks your answers too.</p>`;

  return html`<${Progress} title=${question.title} position=${position + 1} steps=${steps}>
      <${To} href="/" back>All questions<//>
    <//>
    <h2>${question.text}</h2>
    ${writing
      ? html`<p class="nudge">${question.nudge}</p>
          <${Form} goal=${first} button=${editing ? "Save" : "Add it"} onSave=${store} />
          ${editing
            ? html`<${Act} class="plain" onAct=${remove}>Remove it<//>`
            : answers.length
              ? html`<${To} class="plain" href=${here} back>Never mind<//>`
              : html`${locks}<${Act} class="plain" onAct=${finish}>Nothing for this one<//>`}`
      : html`<ul class="answers" onAnimationEnd=${() => (landing = null)}>
            ${answers.map((x) => html`<li key=${x.id} class=${x.id === landing ? "landing" : ""}>
              <${Card} goal=${x} href="${here}?edit=${x.id}">
                ${!question.help &&
                html`<small>${x.who === "together" ? "Together" : "Just me"}. ${x.when}.</small><${Wanted} goal=${x} />`}
              <//>
            </li>`)}
          </ul>
          <${To} class="btn hollow" href="${here}?add">Add another<//>
          ${locks}
          <${Act} class="btn end" onAct=${finish}>${last ? "Finish" : "Next"}<//>`}`;
}
Answer.exists = (key) => state.questions.some((q) => q.key === key);

function HelpForm({ goal, onSave, button }) {
  const [text, setText] = useState(goal.text ?? "");
  return html`<${Text} class="entry" aria-label="Your answer" placeholder="Your answer" value=${text} onText=${setText} />
    <${Picture} of=${goal.question} />
    <${Act} class="btn add" disabled=${!text.trim()} onAct=${() => onSave({ text })}>${button}<//>`;
}
