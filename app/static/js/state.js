export let state = JSON.parse(document.getElementById("state").textContent);
export let trouble = "";

const OFFLINE = "That didn't save. Check your connection and try again.";
let draw;

export function start(drawScreen) {
  draw = drawScreen;
  addEventListener("popstate", (e) => draw(e.hasUAVisualTransition ? null : "back"));
  document.addEventListener("visibilitychange", () => document.hidden || refresh());
  draw();
}

export function go(path, direction = "forward") {
  trouble = "";
  history.pushState(null, "", path);
  draw(direction);
}

/** Says what's wrong, without asking the server. */
export function complain(text) {
  trouble = text;
  draw();
}

/** The page for the step they're on, or the start page once the current step is finished. */
export function nextPage(current) {
  const [step, target] = state.step;
  return step === current ? `/${target ? `${step}/${target}` : step}` : "/";
}

async function ask(url, options) {
  const reply = await fetch(`/api${url}`, options);
  if (reply.status === 401) location.assign("/login");
  return [reply.status, await reply.json()];
}

export async function refresh() {
  const before = JSON.stringify(state);
  const [status, latest] = await ask("/state").catch(() => []);
  if (status !== 200 || JSON.stringify(latest) === before) return;
  const moved = latest.step[0] !== state.step[0];
  state = latest;
  if (moved && state.step[0] === "plan") return go("/year"); // the other person has just settled it
  draw(moved && location.pathname === "/" ? "forward" : null);
}

// One at a time, so a slow reply can't overwrite a newer one.
let queue = Promise.resolve();

/** Save something, then go to the next page if there is one. Returns true once the server has it. */
export function save(url, body = {}, next = null, direction = "forward") {
  const sent = queue.then(async () => {
    const file = body instanceof Blob;
    const options = {
      method: "POST",
      headers: file ? {} : { "Content-Type": "application/json" },
      body: file ? body : JSON.stringify(body),
    };
    const [status, reply] = await ask(url, options).catch(() => [0, { error: OFFLINE }]);
    trouble = reply.error ?? "";
    if (status === 200 || status === 409) state = reply;
    if (status === 409) go("/", "back");
    else if (status === 200 && next) go(typeof next === "function" ? next() : next, direction);
    else draw();
    return status === 200;
  });
  queue = sent.catch(() => {});
  return sent;
}
