import { useState } from "preact/hooks";
import { Act, byId, draft, GoalForm, html, Pips, Points, Promised, Text, To, When } from "../bits.js";
import { save, state } from "../state.js";

const setStatus = (goal, status, next) => save(`/goal/${goal.id}/status`, { status }, next, "back");

export function Plan() {
  const { other } = state;
  const asked = state.my_ideas.filter((x) => x.vote === null && x.status === "active");
  return html`<h1>The plan</h1>
    <p class="lead">${state.year}</p>
    ${state.new_ideas.map(
      (x) => html`<${To} class="news bg-them" href="/imin/${x.id}" key=${x.id}>
        <small>${other.name} has a new idea</small><b>${x.text}</b>
      <//>`,
    )}
    <section class="band col full bg-both">
      <h2>Ours</h2>
      <${Goals} goals=${state.ours} mine />
      ${asked.map(
        (x) => html`<div class="goal" key=${x.id}>
          <${To} href="/goal/${x.id}"><h3>${x.text}</h3><//>
          <small>Waiting for ${other.name} to say they're in</small>
        </div>`,
      )}
    </section>
    <section class="band col full bg-me"><h2>Mine</h2><${Goals} goals=${state.mine} mine /></section>
    <section class="band col full bg-them"><h2>${other.name}'s</h2><${Goals} goals=${state.theirs} /></section>
    ${state.maybes.length > 0 &&
    html`<section class="after">
      <h3 class="group">Ask again in June</h3>
      ${state.maybes.map(
        (x) => html`<div class="row pair" key=${x.id}><b>${x.text}</b>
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
        (x) => html`<div class="row pair" key=${x.id}><b>${x.text}</b>
          <span class="choice"><${Act} onAct=${() => setStatus(x, "active")}>
            ${x.vote === "no" ? "Keep it, just for me" : "Bring it back"}
          <//></span></div>`,
      )}
    </details>`}
    <${To} class="btn end" href="/add">Add a goal<//>
    <p class="links"><a href="/plan/print">Print it</a><a href="/plan.md" download="plan-${state.year}.md">Save as Markdown</a></p>`;
}

function Goals({ goals, mine }) {
  if (!goals.length) return html`<p>Nothing here yet.</p>`;
  return goals.map((x) => {
    const title = html`<h3>${x.text}</h3>`;
    return html`<div class="goal ${x.status === "done" ? "finished" : ""}" key=${x.id}>
      <div class="pair">${mine ? html`<${To} href="/goal/${x.id}">${title}<//>` : title}<${Pips} goal=${x} /></div>
      <small>${x.status === "done" ? "Done" : x.when}</small>
      ${x.promise && html`<${Promised} goal=${x} />`}
      ${!mine &&
      !x.points_other &&
      html`<p>New. How much do you want this for ${state.other.name}?</p>
        <${Points} look="mine" onPick=${(points) => save(`/rate/${x.id}`, { points })} />`}
    </div>`;
  });
}

export function Add() {
  const add = (goal) => save("/add", goal, "/plan", "back");
  return html`<h2>What else do you want to do?</h2>
    <p class="nudge">If it's for both of you, ${state.other.name} gets asked first.</p>
    <${GoalForm} goal=${{ who: "me" }} button="Add it" onSave=${add} />
    <${To} class="plain" href="/plan" back>Never mind<//>`;
}
Add.background = () => "bg-me";

const editable = (id) => byId([...state.ours, ...state.mine, ...state.my_ideas], id);

export function Change({ target }) {
  const [goal, setGoal] = useState(() => draft(editable(target)));
  const set = (change) => setGoal({ ...goal, ...change });
  const keep = () => save(`/goal/${goal.id}`, goal, "/plan", "back");
  const mark = (status) => () => setStatus(goal, status, "/plan");
  return html`<h2>Change this goal</h2>
    <${Text} class="entry" aria-label="The goal" value=${goal.text} onText=${(text) => set({ text })} />
    <${When} goal=${goal} set=${set} />
    <${Act} class="btn end" disabled=${!goal.text.trim()} onAct=${keep}>Save<//>
    <div class="two">
      ${goal.status === "done"
        ? html`<${Act} class="btn hollow" onAct=${mark("active")}>Not done yet<//>`
        : html`<${Act} class="btn hollow" onAct=${mark("done")}>It's done<//>`}
      <${Act} class="btn hollow" onAct=${mark("dropped")}>Drop it<//>
    </div>
    <${To} class="plain" href="/plan" back>Never mind<//>`;
}
Change.background = (id) => (editable(id)?.who === "together" ? "bg-both" : "bg-me");
Change.exists = editable;
