import { useState } from "preact/hooks";
import { Act, html, To, Who } from "../bits.js";
import { quiet, setQuiet } from "../sound.js";
import { complain, save, state } from "../state.js";

const Switch = ({ on, onFlip, children }) =>
  html`<button type="button" class="switch" role="switch" aria-checked=${on} onClick=${onFlip}><span>${children}</span><i></i></button>`;

export function Settings() {
  const { me } = state;
  const [silent, setSilent] = useState(quiet());
  const [form, setForm] = useState({ email: me.email, password: "", current: "" });
  const [saved, setSaved] = useState(false);
  const [sending, setSending] = useState(false);
  const [saving, setSaving] = useState(false);

  const setPhoto = async (e) => {
    const [file] = e.target.files;
    e.target.value = ""; // or picking the same photo again does nothing
    if (!file) return;
    if (file.size > state.max_photo) return complain(`That photo is too big. Pick one under ${state.max_photo / 2 ** 20} MB.`);
    setSending(true);
    await save("/photo", file);
    setSending(false);
  };
  const flipSound = () => {
    setQuiet(!silent);
    setSilent(!silent);
  };
  const field = (name, label, rest) => html`<label>${label}
    <input value=${form[name]} onInput=${(e) => setForm({ ...form, [name]: e.target.value })} ...${rest} /></label>`;
  const keep = async (e) => {
    e.preventDefault();
    setSaved(false);
    setSaving(true);
    const ok = await save("/account", form);
    setSaving(false);
    if (!ok) return;
    setForm({ ...form, password: "", current: "" });
    setSaved(true);
  };

  return html`<div class="top"><h1>Settings</h1><${To} href="/" back>Done<//></div>
    <div class="portrait"><${Who} of=${me.id} large />
      <div><h3>${me.name}</h3>
        <label class="link">${sending ? "Adding it…" : me.photo ? "Change your photo" : "Add a photo"}<input type="file" accept="image/*" disabled=${sending} onChange=${setPhoto} /></label>
        ${me.photo && html`<${Act} class="link" onAct=${() => save("/photo", new Blob([]))}>Remove it<//>`}</div>
    </div>
    <${Switch} on=${!silent} onFlip=${flipSound}>Sounds on this phone<//>
    ${state.can_email &&
    html`<${Switch} on=${me.emails} onFlip=${() => save("/emails", { on: !me.emails })}>Email me when it's my turn<//>`}
    <form class="stack account" onSubmit=${keep}>
      <h2>Signing in</h2>
      ${field("email", "Email", { type: "email", required: true, autocomplete: "username" })}
      ${field("password", "New password", { type: "password", minlength: 8, autocomplete: "new-password", placeholder: "Leave empty to keep it" })}
      ${field("current", "Current password", { type: "password", required: true, autocomplete: "current-password" })}
      <button class="btn" disabled=${saving}>Save</button>
      <p class="note" role="status">${saved && "Saved."}</p>
    </form>
    <form method="post" action="/signout"><button class="plain">Sign out</button></form>`;
}
