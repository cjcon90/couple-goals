import { useState } from "preact/hooks";
import { Act, BothWant, byId, Choice, draft, GoalForm, html, Nine, Promised, Text, To, useNews, When, Who, whose } from "../bits.js";
import { Picture } from "../pictures.js";
import { chime } from "../sound.js";
import { save, state } from "../state.js";

/** Before "That's the plan", either person can change any goal, on either phone. */
const drafting = () => state.step[0] === "draft";

const faces = () => ["both", state.me.id, state.other.id].map((of) => [of, html`<${Who} of=${of} />`]);

const setStatus = (goal, status, next) => save(`/goal/${goal.id}/status`, { status }, next, "back");

const byWanted = (a, b) => (b.total ?? 0) - (a.total ?? 0) || b.points_author - a.points_author || a.id - b.id;

/** Goals under what they're about, with the most wanted first. */
export function groups(goals) {
  const sorted = [...goals].sort(byWanted);
  return [...new Set(sorted.map((x) => x.question))].map((key) => ({
    key,
    title: state.questions.find((q) => q.key === key)?.title ?? "Other",
    goals: sorted.filter((x) => x.question === key),
  }));
}

export function Plan() {
  const { other } = state;
  const [only, setOnly] = useState("all");
  useNews(drafting());
  const asked = state.my_ideas.filter((x) => x.vote === null && x.status === "active");
  const goals = [...state.ours, ...asked, ...state.mine, ...state.theirs];
  const shown = goals.filter((x) => only === "all" || whose(x) === only);

  return html`<div class="top"><h1>${drafting() ? "Go over it together" : "The plan"}</h1><${To} href="/settings">Settings<//></div>
    ${drafting() && html`<p class="lead">Tap a goal to change it, drop it, or combine it with another one.</p>`}
    <${Choice} look="pick filter" label="Whose goals" options=${[["all", "All"], ...faces()]} value=${only} onPick=${setOnly} />
    ${state.new_ideas.map(
      (x) => html`<${To} class="card key news" href="/imin/${x.id}" key=${x.id}><${Picture} of=${x.question} shape="square" />
        <div class="about"><small>${other.name} has a new idea</small><h3>${x.text}</h3></div><//>`,
    )}
    <div class="arriving" key=${only}>
      ${!shown.length && html`<p class="note">Nothing here yet.</p>`}
      ${groups(shown).map(
        (group) => html`<section key=${group.key}>
          <div class="heading"><${Picture} of=${group.key} shape="square" /><h2>${group.title}</h2></div>
          ${group.goals.map((x) => html`<${Goal} key=${x.id} goal=${x} />`)}
        </section>`,
      )}
    </div>
    ${state.maybes.length > 0 &&
    html`<section class="after">
      <h3 class="group">Ask again in June</h3>
      ${state.maybes.map(
        (x) => html`<div class="box pair" key=${x.id}><b>${x.text}</b>
          <span class="choice">
            <${Act} onAct=${() => save(`/decide/${x.id}`, { choice: "in" })}>In<//>
            <${Act} onAct=${() => save(`/decide/${x.id}`, { choice: "out" })}>Out<//>
          </span></div>`,
      )}
    </section>`}
    ${state.dropped.length > 0 &&
    html`<details class="after">
      <summary>Dropped</summary>
      ${state.dropped.map(
        (x) => html`<div class="box pair" key=${x.id}><b>${x.text}</b>
          <span class="choice"><${Act} onAct=${() => setStatus(x, "active")}>
            ${x.vote === "no" ? `Keep it, just for ${x.author_id === state.me.id ? "me" : other.name}` : "Bring it back"}
          <//></span></div>`,
      )}
    </details>`}
    ${drafting()
      ? html`<${Act} class="btn end" onAct=${() => save("/settle", {}, "/year")}>That's the plan<//>`
      : html`<${To} class="btn end" href="/add">Add a goal<//>
          <p class="links"><a href="/plan/print">Print it</a><a href="/plan.md" download="plan-${state.year}.md">Save as Markdown</a></p>`}`;
}

function Goal({ goal }) {
  const { name } = state.other;
  const waiting = goal.who === "together" && goal.vote === null;
  const unrated = !drafting() && goal.who === "me" && !goal.points_other && goal.author_id !== state.me.id;
  const about = html`<div><h3>${goal.text}</h3>
      <small>${waiting ? `Waiting for ${name} to say they're in` : goal.status === "done" ? "Done" : goal.when}</small>
      ${unrated && html`<p class="ask-them">New. How much do you want this for ${name}?</p>`}
      ${goal.promise && html`<${Promised} goal=${goal} />`}</div>
    <${Who} of=${whose(goal)} />`;
  const look = `goal-line ${goal.status === "done" ? "finished" : ""}`;
  const href = unrated ? `/swap/${goal.id}` : editable(goal.id) && `/goal/${goal.id}`;
  return href ? html`<${To} class=${look} href=${href}>${about}<//>` : html`<div class=${look}>${about}</div>`;
}

const goalQuestions = () => state.questions.filter((q) => !q.help);

export function Add({ target }) {
  const add = async (goal) => (await save("/add", goal, "/plan", "back")) && chime(2);
  const never = html`<${To} class="plain" href="/plan" back>Never mind<//>`;
  if (!target) {
    const all = goalQuestions();
    return html`<h2>What's it about?</h2>
      <${Nine} questions=${all} coloured=${all.map((q) => q.key)} href=${(q) => `/add/${q.key}`} />${never}`;
  }
  const { key, who } = byKey(target);
  return html`<h2>What else do you want to do?</h2>
    <p class="nudge">If it's for both of you, ${state.other.name} gets asked first.</p>
    <${GoalForm} goal=${{ question: key, who }} button="Add it" onSave=${add} />${never}`;
}
const byKey = (key) => goalQuestions().find((q) => q.key === key);
Add.exists = (key) => !key || byKey(key);

const inPlan = () => [...state.ours, ...state.mine, ...(drafting() ? state.theirs : [])];
const editable = (id) => byId([...inPlan(), ...state.my_ideas], id);

const Lost = ({ goal }) => html`<div class="lost"><b>This promise will be dropped:</b><${Promised} goal=${goal} /></div>`;

export function Change({ target }) {
  const [goal, setGoal] = useState(() => ({ ...draft(editable(target)), whose: whose(editable(target)) }));
  const set = (change) => setGoal({ ...goal, ...change });
  const keep = () => save(`/goal/${goal.id}`, goal, "/plan", "back");
  const mark = (status) => async () => (await setStatus(goal, status, "/plan")) && status === "done" && chime(3);
  const combine =
    Combine.exists(target) &&
    html`<${To} class=${drafting() ? "btn hollow" : "plain"} href="/combine/${goal.id}">Same as another one<//>`;
  return html`<h2>Change this goal</h2>
    <${Picture} of=${goal.question} />
    <${Text} class="entry" aria-label="The goal" value=${goal.text} onText=${(text) => set({ text })} />
    ${drafting() &&
    html`<h3 class="ask">Who's it for?</h3>
      <${Choice} look="pick" label="Who's it for" options=${faces()} value=${goal.whose} onPick=${(of) => set({ whose: of })} />
      ${goal.promise && goal.whose === 3 - goal.author_id && html`<${Lost} goal=${goal} />`}`}
    <${When} goal=${goal} set=${set} />
    ${goal.points_other && html`<h3 class="ask">How much you want it</h3><${BothWant} goal=${goal} />`}
    ${goal.comment && html`<q class="said">${goal.comment}</q>`}
    <${Act} class="btn end" disabled=${!goal.text.trim()} onAct=${keep}>Save<//>
    <div class="two">
      ${drafting()
        ? combine
        : goal.status === "done"
          ? html`<${Act} class="btn hollow" onAct=${mark("active")}>Not done yet<//>`
          : html`<${Act} class="btn hollow" onAct=${mark("done")}>It's done<//>`}
      <${Act} class="btn hollow" onAct=${mark("dropped")}>Drop it<//>
    </div>
    ${!drafting() && combine}
    <${To} class="plain" href="/plan" back>Never mind<//>`;
}
Change.exists = editable;

/** What a goal could be the same as. The ones in its own category come first. */
function matches(goal) {
  const others = inPlan().filter((x) => x.id !== goal.id && x.status === "active");
  return groups(others).sort((a, b) => (b.key === goal.question) - (a.key === goal.question));
}

/** Two goals that turn out to be the same one. */
export function Combine({ target }) {
  const first = byId(inPlan(), target);
  const [second, setSecond] = useState(null);
  const back = html`<${To} class="plain" href="/goal/${target}" back>Never mind<//>`;
  if (second) return html`<${OneOfTwo} goals=${[first, second]} onBack=${() => setSecond(null)} />`;
  return html`<h2>Which one is the same as “${first.text}”?</h2>
    ${matches(first).map(
      (group) => html`<section key=${group.key}>
        <div class="heading"><${Picture} of=${group.key} shape="square" /><h2>${group.title}</h2></div>
        ${group.goals.map(
          (x) => html`<button type="button" class="goal-line" key=${x.id} onClick=${() => setSecond(x)}>
            <div><h3>${x.text}</h3><small>${x.when}</small></div><${Who} of=${whose(x)} /></button>`,
        )}
      </section>`,
    )}${back}`;
}
Combine.exists = (id) => {
  const goal = byId(inPlan(), id);
  return goal?.status === "active" && matches(goal).length > 0;
};

function OneOfTwo({ goals, onBack }) {
  const [goal, setGoal] = useState(() => draft(goals[0]));
  const [from, setFrom] = useState(goals[0].id);
  const set = (change) => setGoal({ ...goal, ...change });
  const use = (id) => {
    setFrom(id);
    setGoal(draft(byId(goals, id)));
  };
  const [first, second] = goals;
  const keep = async () =>
    (await save(`/goal/${first.id}/combine/${second.id}`, goal, "/plan", "back")) && chime(2);
  return html`<h2>Make them one goal</h2>
    <p class="nudge">Start from either one, then change what you like.</p>
    <div class="either" role="radiogroup" aria-label="Start from">
      ${goals.map(
        (x) => html`<button type="button" role="radio" aria-checked=${x.id === from} onClick=${() => use(x.id)}>
          <div><h3>${x.text}</h3><small>${x.when}</small></div><${Who} of=${whose(x)} /></button>`,
      )}
    </div>
    <${Text} class="entry" aria-label="The goal" value=${goal.text} onText=${(text) => set({ text })} />
    <${When} goal=${goal} set=${set} />
    ${whose(first) !== whose(second) && html`<p class="says"><${Who} of="both" />It'll be for both of you.</p>`}
    ${first.promise && second.promise && html`<${Lost} goal=${second} />`}
    <${Act} class="btn end" disabled=${!goal.text.trim()} onAct=${keep}>Make it one goal<//>
    <button type="button" class="plain" onClick=${onBack}>Pick a different one</button>`;
}
