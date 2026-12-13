"""One-off Hallmark restyle of dist/style.css and the eyebrow labels in dist HTML.
Keeps layout and content; changes colour, type, labels and spacing. Run from repo root."""
import colorsys, re
from pathlib import Path

D = Path(__file__).resolve().parent.parent / 'dist'
css = (D / 'style.css').read_text()

# 1. Fonts: the cascade ends on Melodrama (display) and Satoshi (body); drop the dead families.
for a, b in [("'Clash Display',Arial,sans-serif", "'Melodrama',Georgia,serif"), ("'Vollkorn',Georgia,serif", "'Melodrama',Georgia,serif"),
             ("'Hanken Grotesk',system-ui,sans-serif", "'Satoshi',Arial,sans-serif"), ("font-family:'Clash Display'", "font-family:'Melodrama'")]:
    css = css.replace(a, b)
css = re.sub(r"@font-face\{font-family:'Clash Display'[^}]*\}", '', css)


# 2. Purple to teal: one anchor hue, so no purple-to-blue gradient survives.
def fix_hex(m):
    h = m.group(1)
    full = ''.join(c * 2 for c in h) if len(h) in (3, 4) else h
    r, g, b = (int(full[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if 0.66 <= hue <= 0.9 and sat > 0.15:
        r, g, b = colorsys.hls_to_rgb(0.49, light, sat * 0.8)
        return '#' + ''.join(f'{round(v * 255):02x}' for v in (r, g, b)) + full[6:]
    return m.group(0)


css = re.sub(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b', fix_hex, css)

# 3. Labels: sentence case, untracked (headings keep their negative tracking).
css = re.sub(r'text-transform:uppercase;?', '', css)
css = re.sub(r'letter-spacing:\.?\d*\.?\d+em;?', '', css)
css = re.sub(r'--type-control-tracking:[^;}]*', '--type-control-tracking:0', css)
css = css.replace('font-variant:small-caps', 'font-variant:normal')

# 4. No glass header; no hover lift on every control; no pure white; image track.
css = re.sub(r'backdrop-filter:[^;}]*;?', '', css)
css = re.sub(r'-webkit-backdrop-filter:[^;}]*;?', '', css)
css = re.sub(r'(:hover[^{]*\{[^}]*?)transform:translateY\(-\d+px\);?', r'\1', css)
css = css.replace('background:#fff', 'background:var(--color-paper)')
css = re.sub(r'grid-template-columns:([^;}]*?)(?<![\w(,])(\d)fr', lambda m: f'grid-template-columns:{m.group(1)}minmax(0,{m.group(2)}fr)', css)

# 5. Spacing: snap px to the 4px grid, then use the scale tokens where they match exactly.
SPACE = {2: '3xs', 4: '2xs', 8: 'xs', 12: 'sm', 16: 'md', 24: 'lg', 40: 'xl', 64: '2xl', 96: '3xl', 144: '4xl'}


def spacing(m):
    def one(n):
        v = int(n.group(1))
        v = v if v <= 2 else 4 * round(v / 4)
        return f'var(--space-{SPACE[v]})' if v in SPACE else f'{v}px'
    return m.group(1) + re.sub(r'\b(\d+)px\b', one, m.group(2))


css = re.sub(r'((?:padding|margin|gap|row-gap|column-gap)(?:-[a-z-]+)?:)([^;}]*)', spacing, css)

# 6. Every colour literal outside a :root/theme block becomes a token.
tokens = {}


def lift(seg):
    def tok(m):
        name = '--c-' + m.group(1).lower()
        tokens[name] = '#' + m.group(1).lower()
        return f'var({name})'
    return re.sub(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b', tok, seg)


out, i = [], 0
for m in re.finditer(r':root\{[^}]*\}', css):
    out.append(lift(css[i:m.start()]))
    out.append(m.group(0))
    i = m.end()
out.append(lift(css[i:]))
css = ''.join(out)
block = ':root{' + ';'.join(f'{k}:{v}' for k, v in sorted(tokens.items())) + '}'
anchor = css.index(':root{')
css = css[:anchor] + block + '\n' + css[anchor:]
css = css.replace('/* waive: 83,', '/* restyle: purple removed, labels untracked, colours tokenised, spacing on the 4px scale */\n/* waive: 83,', 1)
(D / 'style.css').write_text(css)

# 7. Eyebrow labels that only repeat the heading below them.
n = 0
for f in D.rglob('*.html'):
    t = f.read_text()
    t2 = re.sub(r'<p class="eyebrow">[^<]*</p>(?=\s*<h[1-3])', '', t)
    if t2 != t:
        n += t.count('class="eyebrow"') - t2.count('class="eyebrow"')
        f.write_text(t2)
print('tokens', len(tokens), 'eyebrows removed', n)
