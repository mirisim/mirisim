"""Draws the profile images in assets/. Run: python3 make.py <Satoshi-Bold.ttf> <komunik logo.png> <propriti white mark.png> <aptiva mark.png>  (needs fonttools, pillow)
Text is drawn as outlines, so no font is needed or shared."""
import base64, io, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

F = TTFont(sys.argv[1]); G = F.getGlyphSet(); CM = F.getBestCmap(); UPM = F["head"].unitsPerEm
INK, PAPER = "#080908", "#F5F4EF"
AMBER, PINE, LIME, GREEN, VIOLET = "#F5A60A", "#0E2B26", "#B4F03C", "#0E3D33", "#8B5CF6"

def width(t, size, track=0): return sum(G[CM[ord(c)]].width for c in t) * size / UPM + track * size * (len(t) - 1)
def text(t, x, y, size, fill, track=0, cls=""):
    k, out = size / UPM, []
    for c in t:
        p = SVGPathPen(G, lambda v: "%g" % round(v)); g = G[CM[ord(c)]]; g.draw(p)
        out.append('<path transform="translate(%.1f %.1f) scale(%.5f %.5f)" d="%s"/>' % (x, y, k, -k, p.getCommands()))
        x += g.width * k + track * size
    return '<g fill="%s"%s>%s</g>' % (fill, ' class="%s"' % cls if cls else "", "".join(out))
def svg(name, w, h, title, style, body):
    open("assets/%s.svg" % name, "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s"><title>%s</title><style>%s</style>%s</svg>\n' % (w, h, w, h, title, title, style, body))

def hero():
    W, H, cx, cy, r = 1200, 680, 900, 280, 205
    steps = ["Problem", "Design", "Build", "Maintain", "Market", "Sell"]
    T = 12  # seconds for the light to go through the six steps
    size, y = 38, 612
    gap = (W - 128 - sum(width(s, size) for s in steps)) / (len(steps) - 1)
    b = '<defs><clipPath id="c"><rect width="%d" height="%d" rx="28"/></clipPath>' % (W, H)
    for i, c in (("a", AMBER), ("l", LIME), ("p", PAPER), ("v", VIOLET)):
        b += '<radialGradient id="%s">%s</radialGradient>' % (i, "".join('<stop offset="%.2f" stop-color="%s" stop-opacity="%.3f"/>' % (o / 8, c, (1 - o / 8) ** 2.1) for o in range(9)))
    b += '</defs><g clip-path="url(#c)"><rect width="%d" height="%d" fill="%s"/>' % (W, H, INK)
    blobs = [("a", 120, -110, 330), ("a", -40, -150, 230), ("l", -110, 125, 320), ("l", 40, 160, 220), ("v", 165, 5, 270), ("p", 125, 125, 200)]
    b += '<g class="orbit">' + "".join('<circle cx="%d" cy="%d" r="%d" fill="url(#%s)"/>' % (cx + dx, cy + dy, q, g) for g, dx, dy, q in blobs) + "</g>"
    b += '<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (cx, cy, r, INK)
    b += text("Zakaria", 64, 104, 44, PAPER, -.01)
    b += text("Problem in.", 58, 292, 146, PAPER, -.035) + text("Product out.", 58, 432, 146, PAPER, -.035)
    b += '<rect x="64" y="536" width="%d" height="2" fill="%s" opacity=".22"/>' % (W - 128, PAPER)
    x, st = 64, ""
    stops = []
    for i, s in enumerate(steps):
        w = width(s, size)
        b += text(s, x, y, size, PAPER, 0, "s s%d" % i)
        stops.append((x, w)); st += ".s%d{animation-delay:%.2fs}" % (i, i * T / 6 - T)
        x += w + gap
    b += '<rect class="light" x="0" y="534" width="100" height="6" rx="3" fill="%s"/></g>' % AMBER
    kf = ""
    for i, (sx, sw) in enumerate(stops):
        a = i * 100 / 6
        kf += "%.2f%%,%.2f%%{transform:translateX(%.1fpx) scaleX(%.4f)}" % (a, a + 11.5, sx, sw / 100)
    kf += "100%%{transform:translateX(%.1fpx) scaleX(%.4f)}" % (stops[0][0], stops[0][1] / 100)
    svg("hero", W, H, "Zakaria. Problem in. Product out. Problem, design, build, maintain, market, sell.",
        ".orbit{transform-origin:%dpx %dpx;animation:o 9s ease-in-out infinite alternate}@keyframes o{from{transform:rotate(-22deg) scale(.96)}to{transform:rotate(4deg) scale(1.05)}}" % (cx, cy)
        + ".s{opacity:.55;animation:s %ds infinite}@keyframes s{0%%,11.5%%{opacity:1}16.6%%,95%%{opacity:.55}100%%{opacity:1}}" % T + st
        + ".light{transform-origin:0 0;transform:translateX(64px) scaleX(%.4f);animation:l %ds cubic-bezier(.6,0,.2,1) infinite}@keyframes l{%s}" % (stops[0][1] / 100, T, kf)
        + "@media(prefers-reduced-motion:reduce){.orbit,.s,.light{animation:none}.s{opacity:1}.light{transform:translateX(64px) scaleX(10.72)}}", b)

def card(name, title, line, bg, ink, mark, link=False):
    W, H = 1200, 270
    b = '<rect width="%d" height="%d" rx="28" fill="%s"/>' % (W, H, bg) + mark
    b += text(title, 286, 138, 104, ink, -.03) + text(line, 290, 204, 40, ink)
    if link: b += '<path d="M1086 112 L1136 62 M1094 62 H1136 V104" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' % ink
    svg(name, W, H, title + ". " + line, "", b)

def main():
    hero()
    card("manaji", "Manaji", "Runs a whole shop.", AMBER, PINE,
         '<svg x="64" y="52" width="166" height="166" viewBox="0 0 100 100"><circle cx="58" cy="34" r="18.5" fill="none" stroke="%s" stroke-width="17"/><path d="M10 44H58V61H10Z M10 44H27V96H10Z" fill="%s"/><circle cx="82" cy="84" r="10.5" fill="#fff"/></svg>' % (PINE, PINE))
    card("medivo", "Medivo", "Runs a medical practice.", GREEN, "#FFFFFF",
         '<svg x="60" y="50" width="176" height="176" viewBox="15 19.5 73 73"><path d="M21,47 A16,16 0 0 1 48,35.38 A16,16 0 0 1 75,47 V62 H65 V47 A6,6 0 0 0 53,47 V74 A5,5 0 0 1 43,74 V47 A6,6 0 0 0 31,47 V74 A5,5 0 0 1 21,74 Z" fill="#fff"/><circle cx="70" cy="69" r="12" fill="%s"/><circle cx="70" cy="69" r="4.5" fill="%s"/></svg>' % (LIME, GREEN))
    def png(path, w, h):
        f = io.BytesIO(); Image.open(path).convert("RGBA").resize((w * 2, h * 2), Image.LANCZOS).save(f, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
    card("propriti", "Propriti", "Runs a property developer's sales.", VIOLET, "#FFFFFF",
         '<image x="79" y="50" width="137" height="170" href="%s"/>' % png(sys.argv[3], 137, 170))
    card("komunik", "Komunik", "Answers your customers on WhatsApp, 24/7.", PAPER, "#0F0F0E",
         '<image x="56" y="45" width="180" height="180" href="%s"/>' % png(sys.argv[2], 180, 180), link=True)
    a = Image.open(sys.argv[4]).convert("RGBA").split()[3].point(lambda v: v if v > 40 else 0); a = a.crop(a.getbbox())
    m = Image.new("RGBA", a.size, "#1F4440"); m.putalpha(a); m = m.resize((336, round(336 * a.height / a.width)), Image.LANCZOS)
    f = io.BytesIO(); m.save(f, "PNG", optimize=True)
    card("aptiva", "Aptiva", "Runs a clinic and its patient forms.", "#B3DFD5", "#1F4440",
         '<image x="62" y="%d" width="168" height="%d" href="data:image/png;base64,%s"/>' % (135 - m.height // 4, m.height // 2, base64.b64encode(f.getvalue()).decode()))
    # neutral mark: a floor of four rooms, one taken
    card("coworking", "Coworking CRM", "Runs a coworking space.", "#C17C74", "#1C1917",
         '<g fill="none" stroke="#1C1917" stroke-width="15"><rect x="76" y="65" width="57" height="57" rx="12"/><rect x="76" y="149" width="57" height="57" rx="12"/><rect x="160" y="149" width="57" height="57" rx="12"/></g><rect x="152" y="57" width="73" height="73" rx="18" fill="#fff"/>')
main()
