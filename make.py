"""Draws the profile images in cards/. Run: python3 make.py <Satoshi-Bold.ttf> <komunik logo.png> <propriti white mark.png> <aptiva mark.png>  (needs fonttools, pillow)
Text is drawn as outlines, so no font is needed or shared."""
import base64, io, math, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

F = TTFont(sys.argv[1]); G = F.getGlyphSet(); CM = F.getBestCmap(); UPM = F["head"].unitsPerEm
BLUE = "#0866FF"
INK, PAPER = "#080908", "#F5F4EF"
AMBER, PINE, LIME, GREEN = "#F5A60A", "#0E2B26", "#B4F03C", "#0E3D33"

def width(t, size, track=0): return sum(G[CM[ord(c)]].width for c in t) * size / UPM + track * size * (len(t) - 1)
def text(t, x, y, size, fill, track=0, cls=""):
    k, out = size / UPM, []
    for c in t:
        p = SVGPathPen(G, lambda v: "%g" % round(v)); g = G[CM[ord(c)]]; g.draw(p)
        out.append('<path transform="translate(%.1f %.1f) scale(%.5f %.5f)" d="%s"/>' % (x, y, k, -k, p.getCommands()))
        x += g.width * k + track * size
    return '<g fill="%s"%s>%s</g>' % (fill, ' class="%s"' % cls if cls else "", "".join(out))
def svg(name, w, h, title, style, body):
    open("cards/%s.svg" % name, "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s"><title>%s</title><style>%s</style>%s</svg>\n' % (w, h, w, h, title, title, style, body))

def intro(name, ink, gloss, colors, shine):
    """Plain text on the page, no card. The role types itself, then each thing I do lights up in turn."""
    W, H, size, step = 1200, 262, 118, .07
    role, x, stops = "Product engineer.", 0, [0]
    # each letter is drawn in font units, so the gloss runs from cap height to baseline
    b = '<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="%d" y2="0">%s</linearGradient><linearGradient id="h"><stop stop-color="%s" stop-opacity="0"/><stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient><clipPath id="c">%s</clipPath></defs>' % (.72 * UPM, "".join('<stop offset="%s" stop-color="%s"/>' % q for q in zip((0, .5, 1), gloss)), shine, shine, shine, "".join(re.findall("<path[^>]*>", text(role, 0, 96, size, ink, -.035))))
    for i, c in enumerate(role):
        b += text(c, x, 96, size, "url(#g)", 0, "t" if c != " " else "").replace('class="t"', 'class="t" style="animation-delay:%.2fs"' % (i * step))
        x += width(c, size) - .035 * size; stops.append(x)
    n, end = len(role), len(role) * step
    b += '<rect class="caret" x="8" y="6" width="7" height="96" fill="%s"/>' % colors[0]
    b += '<g clip-path="url(#c)"><rect class="shine" x="-300" y="0" width="260" height="130" fill="url(#h)"/></g>'
    words, k = [["Problem in, product out. ", "*I solve it, ", "*design it, "], ["*build it, ", "*ship it, ", "*maintain it, ", "*market it, ", "*sell it."]], 0
    for row, line in enumerate(words):
        x, y = 4, 176 + row * 64
        for w in line:
            v = w.lstrip("*")
            b += text(v, x, y, 47, ink, -.01, "dim" if w[0] == "*" else "")
            if w[0] == "*": b += text(v.rstrip(" ,."), x, y, 47, colors[k % len(colors)], -.01, "v v%d" % k); k += 1
            x += width(v, 47, -.01)
    T = 1.6 * k
    svg(name, W, H, "Product engineer. Problem in, product out. I solve it, design it, build it, ship it, maintain it, market it, sell it.",
        ".t{animation:t .01s both}@keyframes t{from{opacity:0}}.caret{transform:translateX(%.0fpx);animation:c %.2fs step-end both,b 1.1s %.2fs step-end infinite}@keyframes b{50%%{opacity:0}}@keyframes c{%s}" % (stops[-1], end, end, "".join("%.2f%%{transform:translateX(%.0fpx)}" % (i * 100 / n, p) for i, p in enumerate(stops[1:])))
        + ".shine{animation:s 5s %.2fs ease-in-out infinite}@keyframes s{0%%{transform:none}45%%,100%%{transform:translateX(1500px)}}" % end + ".dim{opacity:.62}.v{opacity:0;animation:v %.1fs infinite}@keyframes v{0%%{opacity:0}2%%,%.1f%%{opacity:1}%.1f%%,100%%{opacity:0}}" % (T, 88 / k, 100 / k + 2) + "".join(".v%d{animation-delay:%.1fs}" % (i, end + .3 + 1.6 * i) for i in range(k)) + STILL + "@media(prefers-reduced-motion:reduce){.dim{opacity:1}}", b)

def roll(c, n, T, dy):
    """n lines shown one after the other in the same place."""
    e = 100 / n
    return ".%s{opacity:0;animation:%s %ds infinite}@keyframes %s{0%%{opacity:0;transform:translateY(%dpx)}%.1f%%,%.1f%%{opacity:1;transform:none}%.1f%%,100%%{opacity:0;transform:translateY(-%dpx)}}" % (c, c, T, c, dy, e * .15, e * .85, e, dy) + "".join(".%s%d{animation-delay:%.2fs}" % (c, i, i * T / n - T) for i in range(n))

STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"

def card(name, title, lines, bg, ink, mark, style="", edge=False, tick="", to="", link=False):
    """600 x 150, plus a 12 gap below. Marks are drawn in a 1200 x 270 frame and scaled. Several lines roll in turn."""
    W, H = 600, 150
    b = '<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W, H, bg)
    if to: b = '<defs><linearGradient id="g"><stop stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % (bg, to) + b.replace(bg, "url(#g)")
    if edge: b += '<rect x="1" y="1" width="%d" height="%d" rx="19" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="2"/>' % (W - 2, H - 2)
    b += '<g transform="translate(5 16.5) scale(.433)">%s</g>' % mark + text(title, 132, 73, 48, ink, -.03)
    if len(lines) == 1: b += text(lines[0], 134, 110, 25, ink)
    else:
        b += "".join(text(l, 134, 110, 25, ink, 0, "r r%d" % i) for i, l in enumerate(lines))
        style += roll("r", len(lines), 2 * len(lines), 12)
    if link: b += '<path d="M550 48l20-20M554 28h16v16" fill="none" stroke="%s" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>' % ink
    if tick:
        cx, cy = 132 + width(title, 48, -.03) + 30, 57
        pts = " ".join("%.1f,%.1f" % (cx + q * math.cos(a), cy + q * math.sin(a)) for a, q in ((i * math.pi / 12, 16.5 if i % 2 else 13.5) for i in range(24)))
        b += '<polygon points="%s" fill="%s" stroke="%s" stroke-width="3" stroke-linejoin="round"/><path d="M%.1f %.1fl5 5.5 9.5-10.5" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>' % (pts, BLUE, BLUE, cx - 7, cy) + text(tick, cx + 26, cy + 7, 21, BLUE)
    svg(name, W, H + 12, title + ". " + " ".join(lines), style and style + STILL + ("@media(prefers-reduced-motion:reduce){.r0{opacity:1}}" if len(lines) > 1 else ""), b)

def main():
    intro("intro-dark", PAPER, ("#7DA6FF", "#2F5DFF", "#2A50F5"), ["#6C97FF"], "#DCE8FF")
    intro("intro-light", "#0F0F0E", ("#2E62FF", "#1238E0", "#0A23B8"), ["#1238E0"], "#8FB4FF")
    card("manaji", "Manaji", ["Runs any commerce business."], AMBER, PINE,
         '<svg x="64" y="52" width="166" height="166" viewBox="0 0 100 100"><circle cx="58" cy="34" r="18.5" fill="none" stroke="%s" stroke-width="17"/><path d="M10 44H58V61H10Z M10 44H27V96H10Z" fill="%s"/><circle class="d" cx="82" cy="84" r="10.5" fill="#fff"/></svg>' % (PINE, PINE),
         ".d{transform-origin:82px 84px;animation:d 3s ease-in-out infinite}@keyframes d{0%,60%,100%{transform:none}72%{transform:translateY(-14px)}84%{transform:none}90%{transform:translateY(-4px)}}")
    card("medivo", "Medivo", ["Runs a medical practice."], GREEN, "#FFFFFF",
         '<svg x="60" y="50" width="176" height="176" viewBox="15 19.5 73 73"><path d="M21,47 A16,16 0 0 1 48,35.38 A16,16 0 0 1 75,47 V62 H65 V47 A6,6 0 0 0 53,47 V74 A5,5 0 0 1 43,74 V47 A6,6 0 0 0 31,47 V74 A5,5 0 0 1 21,74 Z" fill="#fff"/><circle class="d" cx="70" cy="69" r="12" fill="%s"/><circle cx="70" cy="69" r="4.5" fill="%s"/></svg>' % (LIME, GREEN),
         ".d{transform-origin:70px 69px;animation:d 2.4s ease-in-out infinite}@keyframes d{0%,30%,100%{transform:none}8%,22%{transform:scale(1.16)}15%{transform:scale(1.02)}}")
    def png(path, w, h):
        f = io.BytesIO(); Image.open(path).convert("RGBA").resize((w * 2, h * 2), Image.LANCZOS).save(f, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
    card("propriti", "Propriti", ["Runs a property developer's business.", "Projects, buildings and units.", "Leads, clients and sales.", "Payments and invoices.", "Site costs, materials and team."], "url(#o)", "#FFFFFF",
         '<defs><linearGradient id="o" x2="0" y2="1"><stop stop-color="#16181D"/><stop offset="1" stop-color="#0A0B0E"/></linearGradient></defs><image x="79" y="50" width="137" height="170" href="%s"/>' % png(sys.argv[3], 70, 87), edge=True, link=True)
    card("komunik", "Komunik", ["Your AI sales and support agent.", "Answers in any language, 24/7.", "Understands voice notes and photos.", "Qualifies leads into your CRM.", "Books appointments.", "Takes orders and ships them."], PAPER, "#0F0F0E",
         '<image x="58" y="45" width="180" height="180" href="%s"/>' % png(sys.argv[2], 90, 90), tick="Meta-verified", link=True)
    a = Image.open(sys.argv[4]).convert("RGBA").split()[3].point(lambda v: v if v > 40 else 0); a = a.crop(a.getbbox())
    m = Image.new("RGBA", a.size, "#FFFFFF"); m.putalpha(a); m = m.resize((168, round(168 * a.height / a.width)), Image.LANCZOS)
    f = io.BytesIO(); m.save(f, "PNG", optimize=True)
    card("aptiva", "Aptiva", ["Appointment management.", "Online booking form.", "SMS reminders.", "Team chat."], "#0B5F59", "#FFFFFF",
         '<image x="62" y="%d" width="168" height="%d" href="data:image/png;base64,%s"/>' % (135 - m.height // 2, m.height, base64.b64encode(f.getvalue()).decode()), to="#178F83")
    # two people at one desk, the second one joins
    person = lambda x, c, o: '<g class="%s" fill="%s"><circle cx="%d" cy="%d" r="19"/><path d="M%d 150v-8a29 29 0 0 1 58 0v8z"/></g>' % (o, c, x, 82, x - 29)
    card("coworking", "Coworking CRM", ["Room bookings.", "Members and subscriptions.", "Check-ins and payments."], "#2438D6", "#FFFFFF",
         '<defs><clipPath id="d"><rect x="50" y="40" width="200" height="110"/></clipPath></defs><g clip-path="url(#d)">' + person(112, "#fff", "") + person(184, "#A9B8FF", "d") + '</g><path d="M66 164H230M88 164V206M208 164V206" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round"/>',
         ".d{animation:d 7s cubic-bezier(.3,0,.1,1) infinite}@keyframes d{0%,72%,100%{transform:none}80%,90%{transform:translateY(100px)}}", to="#4C6BFF")
    # the two ticks of the logo are drawn one after the other
    ticks = ["M3.32 -78.43C1.39 -85.72 5.46 -91.00 13.00 -91.00L22.00 -91.00C33.60 -91.00 44.72 -83.05 48.47 -72.08L55.03 -52.89C55.59 -51.24 56.25 -51.28 56.60 -52.99L69.39 -115.27C70.90 -122.65 77.46 -128.00 85.00 -128.00L98.00 -128.00C115.40 -128.00 123.10 -116.39 116.34 -100.36L88.77 -35.01C80.20 -14.70 58.65 -0.00 37.46 -0.00L37.46 -0.00C29.65 -0.00 22.50 -5.69 20.43 -13.54Z",
             "M106.27 -52.05C105.53 -54.85 105.81 -58.82 106.94 -61.49L115.89 -82.71C117.92 -87.52 122.45 -91.00 126.67 -91.00L126.67 -91.00C133.24 -91.00 139.90 -85.44 142.53 -77.75L151.03 -52.89C151.59 -51.24 152.34 -51.26 152.82 -52.94L183.44 -160.50C185.51 -167.75 192.46 -173.00 200.00 -173.00L213.00 -173.00C230.40 -173.00 238.10 -161.39 231.34 -145.36L184.77 -35.01C176.20 -14.70 154.65 -0.00 133.46 -0.00L133.46 -0.00C125.65 -0.00 118.50 -5.69 116.43 -13.54Z"]
    card("wasmeh", "Wasmeh", ["Sales pages and order desk.", "Spots fake orders.", "Ads learn from real sales only.", "Connects to 17 couriers."], "#FFEFEA", "#14110F",
         '<svg x="60" y="62" width="176" height="130" viewBox="0 -175 236 175" fill="#FF5A36"><path class="k" d="%s"/><path class="k l" d="%s"/></svg>' % tuple(ticks),
         ".k{animation:k 5s ease-out infinite}.l{animation-delay:.35s}@keyframes k{0%{opacity:0;transform:translateY(-26px)}7%,92%{opacity:1;transform:none}100%{opacity:0;transform:none}}")
main()
