"""Adds the accented letters that Gabarito is missing, most of them Vietnamese.

    python add_accents.py Gabarito.ttf HankenGrotesk.ttf gabarito.woff2

Needs fonttools and brotli. Both fonts are the variable ones from github.com/google/fonts.
Letters, dots and most accents are Gabarito's own. The hook and the horn come from Hanken Grotesk.
"""

import sys
import unicodedata
from array import array
from math import dist

from fontTools.misc.roundTools import otRound
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables, ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont

GRAVE, ACUTE, HOOK, TILDE, DOT = TONES = "\u0300\u0301\u0309\u0303\u0323"
HORN, DOT_ABOVE = "\u031b\u0307"
STACKED = "\u0302\u0306"  # circumflex and breve
OVERLAP = 0x40
SMALLER = 0.88  # a tone that shares the space with a circumflex or a breve
CLEAR = 28  # the least space between the two
ROOM = {"o": 28, "u": 28, "O": 28, "U": 64}  # extra width, or the horn runs into the next letter


def joined(letter):
    return unicodedata.normalize("NFC", letter)


def split(letter):
    return unicodedata.normalize("NFD", letter)


class Shape:
    """Outlines, each a list of points and their on-curve flags."""

    def __init__(self, contours):
        self.contours = contours

    def __add__(self, other):
        return Shape(self.contours + other.contours)

    def _each(self, change):
        return Shape([([change(*p) for p in points], flags) for points, flags in self.contours])

    def move(self, x, y):
        return self._each(lambda a, b: (a + x, b + y))

    def scale(self, by):
        return self._each(lambda a, b: (a * by, b * by))

    def _range(self, axis):
        values = [point[axis] for points, _ in self.contours for point in points]
        return min(values), max(values)

    left = property(lambda self: self._range(0)[0])
    right = property(lambda self: self._range(0)[1])
    bottom = property(lambda self: self._range(1)[0])
    top = property(lambda self: self._range(1)[1])
    middle = property(lambda self: sum(self._range(0)) / 2)

    def _traced(self):
        """Points all the way around the outlines, close together."""
        steps = [n / 12 for n in range(12)]
        for points, flags in self.contours:
            full = []  # with the halfway points that the format leaves out
            for i, ((x, y), on) in enumerate(zip(points, flags, strict=True)):
                (x2, y2), next_on = points[(i + 1) % len(points)], flags[(i + 1) % len(points)]
                full.append((x, y, on))
                if not on and not next_on:
                    full.append(((x + x2) / 2, (y + y2) / 2, 1))
            for i, (x, y, on) in enumerate(full):
                x1, y1, _ = full[i - 1]
                x2, y2, next_on = full[(i + 1) % len(full)]
                for t in steps:
                    if not on:
                        a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
                        yield a * x1 + b * x + c * x2, a * y1 + b * y + c * y2
                    elif next_on:
                        yield x + (x2 - x) * t, y + (y2 - y) * t

    def gap(self, other):
        theirs = list(other._traced())
        return min(dist(a, b) for a in self._traced() for b in theirs)

    def edge(self, height):
        """The rightmost point at a height. A tail at the foot of a letter doesn't count."""
        found = []
        for points, _ in self.contours:
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1], strict=True):
                if min(y1, y2) <= height <= max(y1, y2):
                    along = (height - y1) / (y2 - y1) if y1 != y2 else x2 > x1
                    found.append(x1 + (x2 - x1) * along)
        return max(found)


class Weight:
    """A font at one weight."""

    def __init__(self, path, weight, scale=1.0):
        self.font = instantiateVariableFont(TTFont(path), {"wght": weight})
        self.names = self.font.getBestCmap()
        self.scale = scale

    def __getitem__(self, letter):
        glyf = self.font["glyf"]
        points, ends, flags = glyf[self.names[ord(letter)]].getCoordinates(glyf)
        starts = [0, *(end + 1 for end in ends[:-1])]
        spans = [slice(start, end + 1) for start, end in zip(starts, ends, strict=True)]
        contours = [(list(points[s]), [flag & 1 for flag in flags[s]]) for s in spans]
        return Shape(contours).scale(self.scale)

    def accent(self, letter, plain):
        """What a letter has on top of the plain one."""
        return Shape(self[letter].contours[len(self[plain].contours) :])

    def width(self, letter):
        return self.font["hmtx"][self.names[ord(letter)]][0]


def matching(path, ours):
    """Hanken Grotesk at the size and thickness of this weight of Gabarito."""
    font = TTFont(path)

    def bounds(letter, weight):
        glyphs = font.getGlyphSet(location={"wght": weight})
        pen = BoundsPen(glyphs)
        glyphs[font.getBestCmap()[ord(letter)]].draw(pen)
        return pen.bounds

    size = ours["x"].top / bounds("x", 400)[3]
    stem = ours["I"].right - ours["I"].left

    def difference(weight):
        left, _, right, _ = bounds("I", weight)
        return abs((right - left) * size - stem)

    return Weight(path, min(range(100, 901, 10), key=difference), size)


def with_horn(plain, f, h):
    horn = h.accent(joined(plain + HORN), plain)
    ours, theirs = f[plain], h[plain]
    level = 0.8 if plain in "oO" else 0.95
    x = ours.edge(ours.top * level) - theirs.edge(theirs.top * level)
    return ours + horn.move(x, ours.top - theirs.top)


def on_top(plain, tone, f, h):
    """A tone on a letter with nothing else above it."""
    a, dotless = ("A", "I") if plain.isupper() else ("a", "ı")
    acute = f.accent(joined(plain + ACUTE), dotless if plain in "iI" else plain)
    if tone == HOOK:
        hook, tilde = h.accent(joined(a + HOOK), a), on_top(plain, TILDE, f, h)
        return hook.move(tilde.middle - hook.middle, acute.bottom - hook.bottom)
    ours, start = f.accent(joined(a + tone), a), f.accent(joined(a + ACUTE), a)
    return ours.move(acute.left - start.left, acute.bottom - start.bottom)


def stacked(letter, tone, f, h):
    """A tone beside or over a circumflex or a breve, where Hanken has it."""
    plain = split(letter)[0]
    lower = f.accent(letter, plain)
    both = h.accent(joined(letter + tone), plain).contours
    their_lower, their_tone = Shape(both[:1]), Shape(both[1:])
    ours = (their_tone if tone == HOOK else on_top(plain, tone, f, h)).scale(SMALLER)
    wider = (lower.right - lower.left) / (their_lower.right - their_lower.left)
    x = lower.middle + (their_tone.middle - their_lower.middle) * wider
    y = lower.bottom + their_tone.bottom - their_lower.bottom
    ours = ours.move(x - ours.middle, y - ours.bottom)
    while ours.gap(lower) < CLEAR:
        ours = ours.move(0, 4)
    return ours


def dot_below(plain, f, h):
    dot = f.accent("ė", "e")
    theirs = Shape(h[joined(plain + DOT)].contours[-1:])
    x = f[plain].middle + theirs.middle - h[plain].middle
    return dot.move(x - dot.middle, theirs.top - dot.top)


def draw(letter, f, h):
    base, *marks = split(letter)
    if marks == [DOT_ABOVE]:
        e, dotted = ("E", "Ė") if base.isupper() else ("e", "ė")
        dot = f.accent(dotted, e)
        return f[base] + dot.move(f[base].middle - dot.middle, max(0, f[base].top - f[e].top))
    tone = next((mark for mark in marks if mark in TONES), None)
    kept = joined(base + "".join(mark for mark in marks if mark in STACKED))
    bare = "ı" if kept == "i" and tone != DOT else kept
    shape = with_horn(base, f, h) if HORN in marks else f[bare]
    if tone == DOT:
        return shape + dot_below(base, f, h)
    if tone:
        return shape + (stacked(kept, tone, f, h) if kept != base else on_top(base, tone, f, h))
    return shape


def missing(names):
    vowels = [vowel + tone for vowel in "aăâeêioôơuưy" for tone in ("", *TONES)]
    letters = [joined(x) for x in vowels + [letter + DOT_ABOVE for letter in "bdfmpst"]]
    return [x for x in letters + [x.upper() for x in letters] if ord(x) not in names]


def add_letter(font, letter, pairs):
    """Draws a letter at both ends of the weights. It takes its spacing from the plain letter."""
    base = split(letter)[0]
    old, new = font.getBestCmap()[ord(base)], f"uni{ord(letter):04X}"
    room = ROOM[base] if HORN in split(letter) else 0
    drawn = [draw(letter, f, h).contours for f, h in pairs]
    light, heavy = ([(otRound(x), otRound(y)) for p, _ in shape for x, y in p] for shape in drawn)
    width, heavy_width = (f.width(base) + room for f, _ in pairs)

    glyph = Glyph()
    glyph.program = ttProgram.Program()
    glyph.program.fromBytecode(b"")
    glyph.numberOfContours = len(drawn[0])
    glyph.coordinates = GlyphCoordinates(light)
    glyph.flags = array("B", [flag for _, flags in drawn[0] for flag in flags])
    glyph.flags[0] |= OVERLAP
    glyph.endPtsOfContours = []
    for points, _ in drawn[0]:
        glyph.endPtsOfContours.append(len(points) + (glyph.endPtsOfContours or [-1])[-1])
    glyph.recalcBounds(font["glyf"])

    changes = [(x2 - x, y2 - y) for (x, y), (x2, y2) in zip(light, heavy, strict=True)]
    changes += [(0, 0), (heavy_width - width, 0), (0, 0), (0, 0)]
    font["glyf"].glyphs[new] = glyph
    font["hmtx"][new] = (width, glyph.xMin)
    font["gvar"].variations[new] = [TupleVariation({"wght": (0.0, 1.0, 1.0)}, changes)]
    widths = font["HVAR"].table.AdvWidthMap.mapping
    widths[new] = widths[old]
    font["GDEF"].table.GlyphClassDef.classDefs[new] = 1
    use(font, letter, new)
    return new, old


def use(font, letter, name):
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[ord(letter)] = name


def add_kerning(font, copies):
    """New letters sit next to others the way their plain letters do."""
    subtables = [sub for lookup in font["GPOS"].table.LookupList.Lookup for sub in lookup.SubTable]
    for pairs in (sub.ExtSubTable for sub in subtables if sub.LookupType == 9):
        if pairs.LookupType != 2:
            continue
        firsts = pairs.Coverage.glyphs
        for new, old in copies.items():
            if pairs.Format == 2:
                for classes in (pairs.ClassDef1.classDefs, pairs.ClassDef2.classDefs):
                    if old in classes:
                        classes[new] = classes[old]
            elif old in firsts:
                pairs.PairSet.append(pairs.PairSet[firsts.index(old)])
            if old in firsts:
                firsts.append(new)
        ids = [font.getGlyphID(name) for name in firsts]
        order = sorted(range(len(ids)), key=ids.__getitem__)
        pairs.Coverage.glyphs = [firsts[i] for i in order]
        if pairs.Format == 1:
            pairs.PairSet = [pairs.PairSet[i] for i in order]
            pairs.PairSetCount = len(order)


def main(gabarito, hanken, out):
    font = TTFont(gabarito, lazy=False)
    font.ensureDecompiled()
    font["HVAR"].table.AdvWidthMap = otTables.VarIdxMap()
    font["HVAR"].table.AdvWidthMap.mapping = {x: i for i, x in enumerate(font.getGlyphOrder())}
    [axis] = font["fvar"].axes
    ends = [Weight(gabarito, weight) for weight in (axis.minValue, axis.maxValue)]
    pairs = [(f, matching(hanken, f)) for f in ends]
    copies = dict(add_letter(font, letter, pairs) for letter in missing(font.getBestCmap()))
    for old, new in ("ţț", "ŢȚ"):  # the same letter, written the old way and the new way
        use(font, old, font.getBestCmap()[ord(new)])
    order = font.getGlyphOrder() + list(copies)
    font.setGlyphOrder(order)
    font["glyf"].glyphOrder = order
    add_kerning(font, copies)
    font.flavor = "woff2"
    font.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
