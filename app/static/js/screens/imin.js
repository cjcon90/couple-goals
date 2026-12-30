import { useRef, useState } from "preact/hooks";
import { Act, byId, html, Points, Progress } from "../bits.js";
import { Picture } from "../pictures.js";
import { chime, note } from "../sound.js";
import { go, nextPage, save, state } from "../state.js";

// The left edge of my circle, in hundredths of the stage's width: at rest, at 1 point, and per point.
const REST = -16;
const FIRST = -5.4;
const STEP = 6.1;
const CAPTIONS = ["", "I'd go along with it.", "I'd like to.", "I'm in.", "I really want to.", "It has to happen this year."];

const longestWord = (name) => Math.max(...name.split(/[\s-]/).map((word) => word.length + 1));
const placeOf = (level) => (level ? FIRST + STEP * (level - 1) : REST);
const levelAt = (x) =>
  x < (REST + FIRST) / 2 ? 0 : Math.min(5, Math.max(1, Math.round((x - FIRST) / STEP) + 1));

export function ImIn({ target }) {
  const idea = byId(state.ideas, target);
  const [level, setLevel] = useState(idea.points_other ?? 0);
  const [done, setDone] = useState(false);
  const position = state.ideas.indexOf(idea) + 1;
  const yours = state.my_ideas.filter((x) => x.status === "active");

  const next = () => nextPage("imin");
  const agreed = () => {
    chime(3);
    setDone(true);
  };
  const agree = async () => (await save(`/vote/${idea.id}`, { vote: "in", points: level })) && agreed();
  const say = (vote) => save(`/vote/${idea.id}`, { vote }, next);
  const same = async (mine) => (await save(`/same/${idea.id}`, { mine })) && agreed();

  return html`${state.step[0] !== "plan" &&
    html`<${Progress} title="Together" position=${position} steps=${state.ideas.map((x) => [x.question, x.vote])} />`}
    <div class="asked"><${Picture} of=${idea.question} shape="square" />
      <div><h2 class="small">${idea.text}</h2><p>${state.other.name}'s idea. <span class="whole">${idea.when}.</span></p></div></div>
    <${Circles} idea=${idea} level=${level} setLevel=${setLevel} done=${done} />
    ${done
      ? html`<p class="caption">It's in, with ${idea.total} points out of 10.</p>
          <${Act} class="btn end" onAct=${() => go(next())}>
            ${state.step[0] === "imin" ? "Next idea" : "Done"}
          <//>`
      : html`<p class="caption" aria-live="polite">
            ${CAPTIONS[level] || html`Drag your circle over ${state.other.name}'s.<br />The further you go, the more you're in.`}
          </p>
          <${Points} value=${level} onPick=${setLevel} />
          <div class="end choices">
            <${Act} class="btn" disabled=${!level} onAct=${agree}>${level ? `I'm in, +${level}` : "I'm in"}<//>
            <${Act} class="btn hollow" onAct=${() => say("maybe")}>Maybe<//>
            <${Act} class="btn hollow" onAct=${() => say("no")}>Not for me<//>
          </div>
          ${yours.length > 0 &&
          html`<details class="same">
            <summary>Same as one of yours?</summary>
            ${yours.map((x) => html`<${Act} class="btn hollow" key=${x.id} onAct=${() => same(x.id)}>${x.text}<//>`)}
          </details>`}`}`;
}

ImIn.exists = (id) => byId(state.ideas, id);

function Circles({ idea, level, setLevel, done }) {
  const stage = useRef(null);
  const drag = useRef(null);
  const [x, setX] = useState(null);
  const over = level > 0 || done;

  const grab = (e) => {
    if (done) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    drag.current = { from: e.clientX, x: placeOf(level), level };
    setX(placeOf(level));
  };
  const move = (e) => {
    if (!drag.current) return;
    const moved = ((e.clientX - drag.current.from) / stage.current.clientWidth) * 100;
    const place = Math.min(placeOf(5), Math.max(REST, drag.current.x + moved));
    setX(place);
    if (levelAt(place) !== level) {
      navigator.vibrate?.(8);
      if (levelAt(place)) note(levelAt(place));
      setLevel(levelAt(place));
    }
  };
  const letGo = () => {
    drag.current = null;
    setX(null);
  };
  // The browser took the touch over to scroll, so the drag never happened.
  const cancel = () => {
    if (drag.current) setLevel(drag.current.level);
    letGo();
  };

  return html`<div ref=${stage} aria-hidden="true"
    class="stage full ${over ? "over" : ""} ${x === null ? "" : "dragging"} ${done ? "done" : ""}"
    style=${{ "--x": String(done ? placeOf(5) : (x ?? placeOf(level))) }}>
    <div class="circle mine" onPointerDown=${grab} onPointerMove=${move} onPointerUp=${letGo} onPointerCancel=${cancel}>
      <span>${over ? "You" : "You?"}${done && html`<small>+${idea.points_other}</small>`}</span>
    </div>
    <div class="circle theirs"><div class="lens"></div></div>
    <span class="who" style=${{ "--longest": String(longestWord(state.other.name)) }}>${state.other.name}${done && html`<small>+${idea.points_author}</small>`}</span>
    ${done ? html`<strong class="total" key="total">${idea.total}</strong>` : html`<strong class="count" key="count">${level ? `+${level}` : ""}</strong>`}
  </div>`;
}
