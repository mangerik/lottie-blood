"""Turns the characters of a TrueType font into Lottie shapes. Needs fontTools."""
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment

k = lambda v: {"a": 0, "k": v}

def chars(path, family, style, text):
    """Entries for a Lottie file's `chars` list."""
    font = TTFont(path); glyphs, cmap, upem = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
    def char(c):
        pen = DecomposingRecordingPen(glyphs); g = glyphs[cmap[ord(c)]]; g.draw(pen)
        e = lambda p: (p[0] * 100 / upem, -p[1] * 100 / upem)
        paths, at = [], None
        def line(p): paths[-1]["v"].append(p); paths[-1]["i"].append((0, 0)); paths[-1]["o"].append((0, 0))
        def curve(q, p):
            s = paths[-1]; a = s["v"][-1]
            s["o"][-1] = ((q[0] - a[0]) * 2 / 3, (q[1] - a[1]) * 2 / 3)
            s["v"].append(p); s["i"].append(((q[0] - p[0]) * 2 / 3, (q[1] - p[1]) * 2 / 3)); s["o"].append((0, 0))
        for op, args in pen.value:
            if op == "moveTo": paths.append({"v": [], "i": [], "o": [], "c": True}); line(e(args[0]))
            elif op == "lineTo": line(e(args[0]))
            elif op == "qCurveTo":
                for q, p in decomposeQuadraticSegment(args): curve(e(q), e(p))
        r = lambda ps: [[round(x, 3), round(y, 3)] for x, y in ps]
        shapes = [{"ty": "sh", "ks": k({**s, "v": r(s["v"]), "i": r(s["i"]), "o": r(s["o"])})} for s in paths]
        return {"ch": c, "size": 100, "style": style, "w": round(g.width * 100 / upem, 3), "fFamily": family,
                "data": {"shapes": [{"ty": "gr", "it": shapes}]} if shapes else {}}
    return [char(c) for c in sorted(set(text)) if ord(c) in cmap]
