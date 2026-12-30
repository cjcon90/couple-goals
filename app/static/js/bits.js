import { useEffect, useRef, useState } from "preact/hooks";
import { calm, html } from "./html.js";
import { Filling, Halves, Picture, Track } from "./pictures.js";
import { note, tock } from "./sound.js";
import { go, refresh, state } from "./state.js";

export { calm, html };

export const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
export const byId = (goals, id) => goals.find((x) => x.id === Number(id));
/** Where a goal's question comes in the list. */
export const place = (goal) => state.questions.findIndex((q) => q.key === goal.question);

/** A first letter, and a second one if the other person's is the same. */
function initials(name, other = "") {
  const [mine, theirs] = [[...name], [...other.toLowerCase()]];
  const same = (letter, i) => letter.toLowerCase() === theirs[i];
  const second = same(mine[0], 0) ? (mine.find((letter, i) => !same(letter, i)) ?? "") : "";
  return mine[0].toUpperCase() + second;
}

function Face({ id }) {
  const [person, other] = id === state.me.id ? [state.me, state.other] : [state.other, state.me];
  return html`<i class="face bg-${id}">
    ${person.photo ? html`<img src=${person.photo} alt="" />` : initials(person.name, other?.name)}
  </i>`;
}

const nameOf = (id) => (id === state.me.id ? state.me.name : state.other.name);

/** Whose it is, as faces: a person's id, or "both". */
export const Who = ({ of, large }) =>
  html`<span class="who-is ${large ? "larger" : ""}" role="img" aria-label=${of === "both" ? "Together" : nameOf(of)}>
    ${(of === "both" ? [1, 2] : [of]).map((id) => html`<${Face} id=${id} />`)}
  </span>`;

export const whose = (goal) => (goal.who === "together" ? "both" : goal.author_id);

/** How much its author wants it. */
export const Wanted = ({ goal }) =>
  html`<span class="wanted" role="img" aria-label="${goal.points_author} out of 5">
    ${[1, 2, 3, 4, 5].map((n) => html`<i class=${n <= goal.points_author ? "on" : ""}></i>`)}
  </span>`;

/** How much each person wants it. */
export const BothWant = ({ goal }) =>
  html`<div class="both-want">
    ${[1, 2].map((id) => {
      const points = id === goal.author_id ? goal.points_author : goal.points_other;
      return html`<${Who} of=${id} /><span role="img" aria-label="${points ?? "No"} points">
        ${[1, 2, 3, 4, 5].map((n) => html`<i class=${n <= points ? `bg-${id}` : ""}></i>`)}
      </span>`;
    })}
  </div>`;

const FOR_ME = [
  "It'd be nice.",
  "I'd like this.",
  "I really want this.",
  "This one matters to me.",
  "It has to happen this year.",
];
const FOR_THEM = [
  "It'd be nice for you.",
  "I'd like this for you.",
  "I really want this for you.",
  "This one matters to me too.",
  "I want this as much as you do.",
];

const hop = (button, i) =>
  button.animate([{}, { transform: "translateY(-8px) scale(1.12)" }, {}], {
    duration: 340,
    delay: i * 45,
    easing: "ease-out",
  });

export function Points({ value, onPick }) {
  const pick = (n) => (e) => {
    navigator.vibrate?.(8);
    note(n);
    if (!calm.matches) [...e.currentTarget.parentNode.children].slice(0, n).forEach(hop);
    onPick(n);
  };
  return html`<div class="points" role="radiogroup" aria-label="Points, 1 to 5">
    ${[1, 2, 3, 4, 5].map(
      (n) => html`<button type="button" role="radio" aria-checked=${n === value}
        class=${n <= value ? "on" : ""} onClick=${pick(n)}>${n}</button>`,
    )}
  </div>`;
}

/** Turns a drag, a tap or the arrow keys on a picture into 1 to 5. onDone gets the number once it's let go. */
function useLevel({ value, onPick, onDone }) {
  const box = useRef(null);
  const drag = useRef(null);
  const latest = useRef(value);
  const [level, setLevel] = useState(null); // how full the picture is during a drag, out of 100
  const lowest = onDone && value ? 1 : 0; // points that have been given can change, but not go away
  latest.current = value;

  const pick = (n) => {
    if (n === latest.current) return;
    latest.current = n;
    navigator.vibrate?.(8);
    if (n) note(n);
    else tock();
    onPick(n);
  };
  const heightOf = (e) => {
    const { bottom, height } = box.current.getBoundingClientRect();
    return Math.min(100, Math.max(0, ((bottom - e.clientY) / height) * 100));
  };
  const stepAt = (height) => Math.max(1, Math.ceil(height / 20));
  const done = () => latest.current && onDone?.(latest.current);
  const grab = (e) => {
    box.current.setPointerCapture(e.pointerId);
    const height = heightOf(e);
    // Touching far from the handle moves it there. Touching near it doesn't make it jump.
    const far = Math.abs(height - value * 20) > 25;
    if (far) pick(stepAt(height));
    drag.current = { offset: far ? 0 : height - value * 20, moved: far, lowest };
  };
  const move = (e) => {
    if (!drag.current) return;
    const height = Math.min(100, Math.max(0, heightOf(e) - drag.current.offset));
    if (Math.abs(height - value * 20) > 4) drag.current.moved = true;
    setLevel(height);
    pick(Math.max(drag.current.lowest, Math.round(height / 20)));
  };
  const letGo = (e) => {
    if (!drag.current) return;
    if (e.type === "pointerup" && !drag.current.moved) pick(stepAt(heightOf(e)));
    drag.current = null;
    setLevel(null);
    done();
  };
  const press = (e) => {
    const change = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[e.key];
    if (!change) return;
    e.preventDefault();
    pick(Math.min(5, Math.max(lowest, value + change)));
    done();
  };

  // Or the browser takes the drag for a flick, and ignores the next tap.
  const ours = (e) => e.preventDefault();

  const slider = {
    ref: box,
    role: "slider",
    tabindex: "0",
    "aria-valuemin": "0",
    "aria-valuemax": "5",
    "aria-valuenow": value,
    "data-points": value,
    onTouchStart: ours,
    onPointerDown: grab,
    onPointerMove: move,
    onPointerUp: letGo,
    onPointerCancel: letGo,
    onKeyDown: press,
  };
  return [slider, `${level ?? value * 20}%`, level === null ? "" : "dragging"];
}

/** Drag up on the picture to say how much you want it. */
export function Want({ of, value = 0, onPick }) {
  const [slider, level, dragging] = useLevel({ value, onPick });
  const says = FOR_ME[value - 1];
  return html`<div class="picture wide want ${dragging}" style=${{ "--level": level }}
      aria-label="How much do you want it?" aria-valuetext=${says ?? "Not picked yet"} ...${slider}>
      <${Filling} of=${of} />
      <div class="handle"><b>${value || "Drag up"}</b></div>
    </div>
    <p class="say" aria-hidden="true">${says ?? "How much do you want it?"}</p>`;
}

/** One of the other person's goals. My half is mine to drag, and theirs fills in after I've let go. */
export function WantForThem({ goal, value, onPick, onDone }) {
  const [slider, level, dragging] = useLevel({ value, onPick, onDone });
  const { me, other } = state;
  const theirs = goal.points_other ? goal.points_author : 0;
  const ask = `How much do you want this for ${other.name}?`;
  const says = FOR_THEM[value - 1];
  return html`<div class="picture wide halves ${dragging}" style=${{ "--mine": level, "--theirs": `${theirs * 20}%` }}
      aria-label=${ask} aria-valuetext=${says ?? "Not picked yet"} ...${slider}>
      <${Halves} of=${goal.question} />
      <div class="handle theirs" data-points=${theirs}><b><${Who} of=${other.id} />${theirs || "?"}</b></div>
      <div class="handle mine" data-points=${value}><b><${Who} of=${me.id} />${value || "Drag up"}</b></div>
    </div>
    <div class="outcome"><p class="say" aria-hidden="true">${says ?? ask}</p>
      ${theirs > 0 && html`<b class="sum" key=${goal.total}>${goal.total}<small>/10</small></b>`}</div>`;
}

/** All the questions as small pictures. The ones in colour are in the list. */
export function Nine({ questions, coloured, href }) {
  return html`<div class="nine">
    ${questions.map((q) => {
      const inside = html`<${Picture} of=${q.key} shape="square" blank=${!coloured.includes(q.key)} />${q.title}`;
      return href ? html`<${To} href=${href(q)}>${inside}<//>` : html`<div>${inside}</div>`;
    })}
  </div>`;
}

export function Choice({ options, value, onPick, look = "choice", label }) {
  return html`<div class=${look} role="radiogroup" aria-label=${label}>
    ${options.map(
      ([key, text]) => html`<button type="button" role="radio" aria-checked=${key === value}
        class=${key === value ? "on" : ""} onClick=${() => onPick(key)}>${text}</button>`,
    )}
  </div>`;
}

export function Progress({ title, position, steps, children }) {
  return html`<${Track} steps=${steps} now=${position - 1} />
    <div class="top"><span>${title}, ${position} of ${steps.length}</span>${children}</div>`;
}

/** A goal with its question's picture. With an address, the whole card is a link. */
export function Card({ goal, href, children }) {
  const inside = html`<${Picture} of=${goal.question} shape="square" />
    <div class="about"><h3>${goal.text}</h3>${children}</div>`;
  const look = `card ${goal.status === "done" ? "finished" : ""}`;
  return href ? html`<${To} class="${look} key" href=${href}>${inside}<//>` : html`<div class=${look}>${inside}</div>`;
}

export const Promised = ({ goal }) =>
  html`<p class="promise"><${Who} of=${3 - goal.author_id} /><span>I'll ${goal.promise}</span></p>`;

/** Looks for news every 10 seconds, while the other person may be changing what's on the screen. */
export const useNews = (on = true) =>
  useEffect(() => {
    if (!on) return;
    const timer = setInterval(refresh, 10_000);
    return () => clearInterval(timer);
  }, [on]);

/** A link that changes screen without loading a new page. */
export function To({ href, back, children, ...rest }) {
  const follow = (e) => {
    e.preventDefault();
    go(href, back ? "back" : "forward");
  };
  return html`<a href=${href} onClick=${follow} ...${rest}>${children}</a>`;
}

/** A button that can't be pressed twice while its save is on the way. */
export function Act({ onAct, disabled, children, ...rest }) {
  const [busy, setBusy] = useState(false);
  const press = async () => {
    setBusy(true);
    await onAct();
    setBusy(false);
  };
  return html`<button type="button" disabled=${busy || disabled} onClick=${press} ...${rest}>${children}</button>`;
}

const HOLD_FOR = 800; // the same as .hold in app.css

/** A button you have to hold down. Keyboards and screen readers only have to press it. */
export function Hold({ onAct, disabled, children }) {
  const [held, setHeld] = useState(false);
  const timer = useRef(null);
  const letGo = () => {
    clearTimeout(timer.current);
    setHeld(false);
  };
  const press = () => {
    setHeld(true);
    timer.current = setTimeout(() => {
      setHeld(false);
      onAct();
    }, HOLD_FOR);
  };
  useEffect(() => () => clearTimeout(timer.current), []);
  return html`<button type="button" class="btn end hold ${held ? "held" : ""}" disabled=${disabled}
    onPointerDown=${press} onPointerUp=${letGo} onPointerLeave=${letGo} onPointerCancel=${letGo}
    onContextMenu=${(e) => e.preventDefault()} onClick=${(e) => e.detail === 0 && onAct()}>
    ${children}<span aria-hidden="true">${children}</span>
  </button>`;
}

const times = (n) => ({ 1: "Once", 2: "Twice" })[n] ?? `${n} times`;

export function Text({ value, onText, boxRef, ...rest }) {
  return html`<textarea ref=${boxRef} rows="1" maxlength="200" value=${value}
    onInput=${(e) => onText(e.target.value)} ...${rest}></textarea>`;
}

export function When({ goal, set }) {
  const pick = (name) => (e) => set({ [name]: e.target.value });
  return html`<h3 class="ask">When?</h3>
    <${Choice} look="pick" label="When" value=${goal.when_kind} onPick=${(when_kind) => set({ when_kind })}
      options=${[["by", "By a month"], ["often", "How often"]]} />
    ${goal.when_kind === "often" &&
    html`<div class="extra">
      <select aria-label="How many times" value=${goal.often_n} onChange=${pick("often_n")}>
        ${Array.from({ length: 31 }, (_, i) => html`<option value=${i + 1}>${times(i + 1)}</option>`)}
      </select>
      <span>a</span>
      <select aria-label="Week, month or year" value=${goal.often_unit} onChange=${pick("often_unit")}>
        ${["week", "month", "year"].map((unit) => html`<option value=${unit}>${unit}</option>`)}
      </select>
    </div>`}
    ${goal.when_kind === "by" &&
    html`<div class="extra">
      <span>By</span>
      <select aria-label="Month" value=${goal.by_month} onChange=${pick("by_month")}>
        ${state.months.map((name, i) => html`<option value=${i + 1}>${name}</option>`)}
      </select>
    </div>`}`;
}

/** What a goal form starts with. Both kinds of when are filled in, so the lists have a first choice. */
export const draft = (goal) => ({
  text: "",
  when_kind: "by",
  ...goal,
  often_n: goal.often_n ?? 1,
  often_unit: goal.often_unit ?? "week",
  by_month: goal.by_month ?? 12,
});

export function GoalForm({ goal: first, onSave, button }) {
  const [goal, setGoal] = useState(draft(first));
  const set = (change) => setGoal((now) => ({ ...now, ...change }));
  const ready = goal.text.trim() && goal.points > 0;
  return html`<${Text} class="entry" aria-label="Your answer" placeholder="Your answer" value=${goal.text}
      onText=${(text) => set({ text })} />
    <${Want} of=${goal.question} value=${goal.points} onPick=${(points) => set({ points })} />
    <h3 class="ask">Who's it for?</h3>
    <${Choice} look="pick" label="Who's it for" value=${goal.who} onPick=${(who) => set({ who })}
      options=${[["me", "Just me"], ["together", "Together"]]} />
    <${When} goal=${goal} set=${set} />
    <${Act} class="btn add" disabled=${!ready} onAct=${() => onSave(goal)}>${button}<//>`;
}
