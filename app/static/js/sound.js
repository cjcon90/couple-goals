const SCALE = [330, 523, 587, 659, 784, 1047];
const CHIME = [784, 1047, 1319];

let audio;

export const quiet = () => localStorage.getItem("quiet") === "yes";
export const setQuiet = (on) => localStorage.setItem("quiet", on ? "yes" : "no");

function tone(from, { to = from, lasts = 0.2, loud = 0.24, after = 0 }) {
  audio ??= new AudioContext();
  audio.resume();
  const start = audio.currentTime + after + 0.005;
  const wave = audio.createOscillator();
  const volume = audio.createGain();
  wave.frequency.setValueAtTime(from, start);
  wave.frequency.exponentialRampToValueAtTime(to, start + lasts);
  volume.gain.setValueAtTime(0, start);
  volume.gain.linearRampToValueAtTime(loud, start + 0.004);
  volume.gain.exponentialRampToValueAtTime(0.0001, start + lasts);
  wave.connect(volume).connect(audio.destination);
  wave.start(start);
  wave.stop(start + lasts);
}

/** A short wooden note, like a xylophone. */
function wood(pitch, after = 0) {
  if (quiet()) return;
  tone(pitch, { after });
  tone(pitch * 4, { after, lasts: 0.05, loud: 0.07 });
}

/** One note for each number of points, going up. */
export const note = (points) => wood(SCALE[points]);

/** Something went well. More notes for bigger things, up to three. */
export const chime = (notes) => CHIME.slice(0, notes).forEach((pitch, i) => wood(pitch, i * 0.1));

/** A button being pressed. */
export const tock = () => quiet() || tone(210, { to: 120, lasts: 0.07 });
