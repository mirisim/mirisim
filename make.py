"""Draws the profile images in art/. Run: python3 make.py <Satoshi-Bold.ttf> <komunik logo.png> <propriti white mark.png> <aptiva mark.png>  (needs fonttools, pillow)
Text is drawn as outlines, so no font is needed or shared."""
import base64, io, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

F = TTFont(sys.argv[1]); G = F.getGlyphSet(); CM = F.getBestCmap(); UPM = F["head"].unitsPerEm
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
    open("art/%s.svg" % name, "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s"><title>%s</title><style>%s</style>%s</svg>\n' % (w, h, w, h, title, title, style, body))

def hero():
    W, H, cx, cy, r, T = 1200, 430, 955, 215, 142, 12
    b = '<defs><clipPath id="c"><rect width="%d" height="%d" rx="28"/></clipPath>' % (W, H)
    for i, c in (("a", AMBER), ("l", LIME), ("p", PAPER)):
        b += '<radialGradient id="%s">%s</radialGradient>' % (i, "".join('<stop offset="%.2f" stop-color="%s" stop-opacity="%.3f"/>' % (o / 8, c, (1 - o / 8) ** 2.1) for o in range(9)))
    b += '</defs><g clip-path="url(#c)"><rect width="%d" height="%d" fill="%s"/>' % (W, H, INK)
    blobs = [("a", 120, -110, 330), ("a", -40, -150, 230), ("l", -110, 125, 320), ("l", 40, 160, 220), ("p", 150, 70, 250)]
    k = r / 205
    b += '<g class="orbit">' + "".join('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="url(#%s)"/>' % (cx + dx * k, cy + dy * k, q * k, g) for g, dx, dy, q in blobs) + "</g>"
    b += '<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (cx, cy, r, INK)
    b += text("Zakaria, product engineer", 60, 84, 34, PAPER, -.01)
    b += text("Problem in.", 55, 208, 112, PAPER, -.035) + text("Product out.", 55, 314, 112, PAPER, -.035)
    says = ["I find a real problem.", "I design the answer.", "I build it.", "I keep it running.", "I market it.", "Then I sell it."]
    b += "".join(text(p, 60, 382, 40, AMBER, -.01, "p p%d" % i) for i, p in enumerate(says)) + "</g>"
    svg("hero", W, H, "Zakaria, product engineer. Problem in. Product out. I find a real problem, design the answer, build it, keep it running, market it, then sell it.",
        ".orbit{transform-origin:%dpx %dpx;animation:o 9s ease-in-out infinite alternate}@keyframes o{from{transform:rotate(-22deg) scale(.96)}to{transform:rotate(4deg) scale(1.05)}}" % (cx, cy)
        + roll("p", len(says), T, 20) + STILL + "@media(prefers-reduced-motion:reduce){.p0{opacity:1}}", b)

def roll(c, n, T, dy):
    """n lines shown one after the other in the same place."""
    e = 100 / n
    return ".%s{opacity:0;animation:%s %ds infinite}@keyframes %s{0%%{opacity:0;transform:translateY(%dpx)}%.1f%%,%.1f%%{opacity:1;transform:none}%.1f%%,100%%{opacity:0;transform:translateY(-%dpx)}}" % (c, c, T, c, dy, e * .15, e * .85, e, dy) + "".join(".%s%d{animation-delay:%.2fs}" % (c, i, i * T / n - T) for i in range(n))

STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"

def card(name, title, lines, bg, ink, mark, style="", edge=False, badge=""):
    """600 x 150, plus a 12 gap below. Marks are drawn in a 1200 x 270 frame and scaled. Several lines roll in turn."""
    W, H = 600, 150
    b = '<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W, H, bg)
    if edge: b += '<rect x="1" y="1" width="%d" height="%d" rx="19" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="2"/>' % (W - 2, H - 2)
    b += '<g transform="translate(5 16.5) scale(.433)">%s</g>' % mark + text(title, 132, 73, 48, ink, -.03)
    if len(lines) == 1: b += text(lines[0], 134, 110, 25, ink)
    else:
        b += "".join(text(l, 134, 110, 25, ink, 0, "r r%d" % i) for i, l in enumerate(lines))
        style += roll("r", len(lines), 2 * len(lines), 12)
    if badge:
        w = width(badge, 19) + 48; x = W - 24 - w
        b += '<rect x="%.0f" y="24" width="%.0f" height="36" rx="18" fill="%s"/><path d="M%.0f 42l5 5 10-11" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' % (x, w, ink, x + 14, LIME) + text(badge, x + 35, 48.5, 19, PAPER)
    svg(name, W, H + 12, title + ". " + " ".join(lines), style and style + STILL + ("@media(prefers-reduced-motion:reduce){.r0{opacity:1}}" if len(lines) > 1 else ""), b)

def skills(name, title, items, color):
    """400 x 290: one skill at a time takes the card's colour."""
    b = '<rect x="1" y="1" width="398" height="288" rx="19" fill="%s" stroke="#fff" stroke-opacity=".16" stroke-width="2"/>' % INK + text(title, 28, 56, 34, color, -.02)
    b += "".join(text(t, 28, 106 + i * 38, 25, PAPER) + text(t, 28, 106 + i * 38, 25, color, 0, "k k%d" % i) for i, t in enumerate(items))
    n = len(items)
    st = ".k{opacity:0;animation:k %ds infinite}@keyframes k{0%%{opacity:0}3%%,17%%{opacity:1}22%%,100%%{opacity:0}}" % (2 * n) + "".join(".k%d{animation-delay:%ds}" % (i, 2 * i - 2 * n) for i in range(n))
    svg(name, 400, 302, title + ": " + ", ".join(items) + ".", st + STILL, b)

def main():
    hero()
    skills("engineering", "Engineering", ["Web development", "Mobile development", "Desktop development", "Deployment", "Maintenance"], AMBER)
    skills("ai", "AI", ["AI agent development", "Custom AI skills", "MCP servers", "Claude", "Codex"], LIME)
    skills("marketing", "Marketing", ["Meta Ads", "SEO", "AEO", "Content creation", "Motion design"], "#BFE3D8")
    card("manaji", "Manaji", ["Runs any commerce business."], AMBER, PINE,
         '<svg x="64" y="52" width="166" height="166" viewBox="0 0 100 100"><circle cx="58" cy="34" r="18.5" fill="none" stroke="%s" stroke-width="17"/><path d="M10 44H58V61H10Z M10 44H27V96H10Z" fill="%s"/><circle class="d" cx="82" cy="84" r="10.5" fill="#fff"/></svg>' % (PINE, PINE),
         ".d{transform-origin:82px 84px;animation:d 3s ease-in-out infinite}@keyframes d{0%,60%,100%{transform:none}72%{transform:translateY(-14px)}84%{transform:none}90%{transform:translateY(-4px)}}")
    card("medivo", "Medivo", ["Runs a medical practice."], GREEN, "#FFFFFF",
         '<svg x="60" y="50" width="176" height="176" viewBox="15 19.5 73 73"><path d="M21,47 A16,16 0 0 1 48,35.38 A16,16 0 0 1 75,47 V62 H65 V47 A6,6 0 0 0 53,47 V74 A5,5 0 0 1 43,74 V47 A6,6 0 0 0 31,47 V74 A5,5 0 0 1 21,74 Z" fill="#fff"/><circle class="d" cx="70" cy="69" r="12" fill="%s"/><circle cx="70" cy="69" r="4.5" fill="%s"/></svg>' % (LIME, GREEN),
         ".d{transform-origin:70px 69px;animation:d 2.4s ease-in-out infinite}@keyframes d{0%,30%,100%{transform:none}8%,22%{transform:scale(1.16)}15%{transform:scale(1.02)}}")
    def png(path, w, h):
        f = io.BytesIO(); Image.open(path).convert("RGBA").resize((w * 2, h * 2), Image.LANCZOS).save(f, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
    card("propriti", "Propriti", ["Runs a property developer's sales."], "url(#o)", "#FFFFFF",
         '<defs><linearGradient id="o" x2="0" y2="1"><stop stop-color="#16181D"/><stop offset="1" stop-color="#0A0B0E"/></linearGradient></defs><image x="79" y="50" width="137" height="170" href="%s"/>' % png(sys.argv[3], 70, 87), edge=True)
    card("komunik", "Komunik", ["Your AI sales and support agent.", "Answers in any language, 24/7.", "Understands voice notes and photos.", "Qualifies leads into your CRM.", "Books appointments.", "Takes orders and ships them."], PAPER, "#0F0F0E",
         '<image x="58" y="45" width="180" height="180" href="%s"/>' % png(sys.argv[2], 90, 90), badge="Meta-verified")
    a = Image.open(sys.argv[4]).convert("RGBA").split()[3].point(lambda v: v if v > 40 else 0); a = a.crop(a.getbbox())
    m = Image.new("RGBA", a.size, "#1F4440"); m.putalpha(a); m = m.resize((168, round(168 * a.height / a.width)), Image.LANCZOS)
    f = io.BytesIO(); m.save(f, "PNG", optimize=True)
    card("aptiva", "Aptiva", ["Runs a clinic and its patient forms."], "#B3DFD5", "#1F4440",
         '<image x="62" y="%d" width="168" height="%d" href="data:image/png;base64,%s"/>' % (135 - m.height // 2, m.height, base64.b64encode(f.getvalue()).decode()))
    # neutral mark: a floor of four rooms, one taken
    card("coworking", "Coworking CRM", ["Runs a coworking space."], "#C17C74", "#1C1917",
         '<g fill="none" stroke="#1C1917" stroke-width="15"><rect x="76" y="65" width="57" height="57" rx="12"/><rect x="160" y="65" width="57" height="57" rx="12"/><rect x="76" y="149" width="57" height="57" rx="12"/><rect x="160" y="149" width="57" height="57" rx="12"/></g><rect class="d" x="152" y="57" width="73" height="73" rx="18" fill="#fff"/>',
         ".d{animation:d 8s cubic-bezier(.6,0,.2,1) infinite}@keyframes d{0%,18%,100%{transform:none}25%,43%{transform:translate(0,84px)}50%,68%{transform:translate(-84px,84px)}75%,93%{transform:translate(-84px,0)}}")
main()
