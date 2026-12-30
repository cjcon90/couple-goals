import { ART } from "./art.js";
import { html } from "./html.js";

const SIZE = { square: "0 0 300 300", wide: "0 0 400 225" };
const PLAIN = `<path d="M0 0h400v300H0z" fill="#ffe36e"/>`; // for a question without a picture

const drawing = (of, shape, look) =>
  html`<svg class=${look} viewBox=${SIZE[shape]} preserveAspectRatio="xMidYMid slice" aria-hidden="true"
    dangerouslySetInnerHTML=${{ __html: ART[of]?.[shape] ?? PLAIN }} />`;

/** A question's picture, in colour or as an outline. */
export const Picture = ({ of, shape = "wide", blank }) =>
  html`<div class="picture ${shape}">${drawing(of, shape, blank ? "outline" : "colour")}</div>`;

/** The outline with the colour over it. --level is how far up the colour goes. */
export const Filling = ({ of, shape = "wide" }) => html`${drawing(of, shape, "outline")}${drawing(of, shape, "colour")}`;

/**
 * A small picture for each category, so there are never more than there are questions. It fills up as its steps
 * get done, and the one you're in has a ring. Each step is a question's key, and whether it's done.
 */
export function Track({ steps, now }) {
  const pictures = [...new Set(steps.map(([key]) => key))].map((key) => {
    const own = steps.map(([of, done], i) => [of, done || i === now]).filter(([of]) => of === key);
    const level = (100 * own.filter(([, done]) => done).length) / own.length;
    const here = key === steps[now][0];
    return html`<i class=${here ? "here" : ""} style=${{ "--level": `${level}%` }}>
      ${here && drawing(key, "square", "faint")}${drawing(key, "square", "colour")}</i>`;
  });
  return html`<div class="track" aria-hidden="true">${pictures}</div>`;
}

/** A square picture that fills up when it's turned on. */
export const Tile = ({ of, on, ...rest }) =>
  html`<div class="tile" style=${{ "--level": on ? "100%" : "0%" }} ...${rest}><${Filling} of=${of} shape="square" /></div>`;

/** The outline, with their half and my half each filled as far as --theirs and --mine. */
export const Halves = ({ of }) =>
  html`${drawing(of, "wide", "outline")}${drawing(of, "wide", "colour theirs")}${drawing(of, "wide", "colour mine")}`;
