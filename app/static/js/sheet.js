import { render } from "preact";
import { html, Promised, Who, whose } from "./bits.js";
import { Picture } from "./pictures.js";
import { groups } from "./screens/plan.js";
import { state } from "./state.js";

const Line = ({ goal }) =>
  html`<div class="goal-line ${goal.status === "done" ? "finished" : ""}">
    <div><h3>${goal.text}</h3><small>${goal.status === "done" ? "Done" : goal.when}</small>
      ${goal.promise && html`<${Promised} goal=${goal} />`}</div>
    <${Who} of=${whose(goal)} />
  </div>`;

const [one, two] = [state.me, state.other].sort((a, b) => a.id - b.id);

render(
  html`<p class="actions"><button class="link" onClick=${() => print()}>Print</button><a class="link" href="/plan">Back</a></p>
    <main class="sheet">
      <header><h1>The plan, ${state.year}</h1>
        <p>${[one, two].map((x) => html`<span><${Who} of=${x.id} />${x.name}</span>`)}</p></header>
      <div class="groups">
        ${groups([...state.ours, ...state.mine, ...state.theirs]).map(
          (group) => html`<section>
            <div class="heading"><${Picture} of=${group.key} shape="square" /><h2>${group.title}</h2></div>
            ${group.goals.map((x) => html`<${Line} goal=${x} />`)}
          </section>`,
        )}
      </div>
    </main>`,
  document.body,
);
