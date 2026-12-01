import base64
import streamlit as st


def _uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


HERO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
<defs>
<linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00c9a7"/><stop offset="1" stop-color="#4b6cb7"/></linearGradient>
<linearGradient id="g2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd86b"/><stop offset="1" stop-color="#f5a623"/></linearGradient>
</defs>
<circle cx="200" cy="150" r="135" fill="#ffffff" opacity=".06"/>
<rect x="150" y="25" width="225" height="160" rx="18" fill="#ffffff" opacity=".12"/>
<rect x="175" y="125" width="28" height="42" rx="5" fill="#00c9a7"/>
<rect x="215" y="100" width="28" height="67" rx="5" fill="#00c9a7"/>
<rect x="255" y="80" width="28" height="87" rx="5" fill="#4dd0e1"/>
<rect x="295" y="55" width="28" height="112" rx="5" fill="#ffd86b"/>
<polyline points="182,112 228,88 270,68 312,42" fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="312" cy="42" r="7" fill="#ffffff"/>
<g transform="rotate(-8 120 210)">
<rect x="28" y="150" width="195" height="118" rx="16" fill="url(#g1)"/>
<rect x="46" y="172" width="36" height="27" rx="5" fill="#ffd86b"/>
<rect x="46" y="226" width="105" height="8" rx="4" fill="#ffffff" opacity=".75"/>
<rect x="46" y="243" width="62" height="8" rx="4" fill="#ffffff" opacity=".45"/>
</g>
<circle cx="305" cy="240" r="32" fill="url(#g2)"/>
<circle cx="305" cy="240" r="24" fill="none" stroke="#ffffff" stroke-width="2" opacity=".7"/>
<text x="305" y="252" font-size="32" font-weight="700" text-anchor="middle" fill="#ffffff" font-family="Arial, sans-serif">&#8377;</text>
<circle cx="360" cy="268" r="20" fill="url(#g2)"/>
<text x="360" y="276" font-size="22" font-weight="700" text-anchor="middle" fill="#ffffff" font-family="Arial, sans-serif">&#8377;</text>
</svg>"""

PATTERN = """<svg xmlns="http://www.w3.org/2000/svg" width="220" height="220" viewBox="0 0 220 220" fill="none" stroke="#ffffff" stroke-opacity=".07" stroke-width="2">
<circle cx="40" cy="40" r="18"/>
<text x="40" y="48" font-size="22" text-anchor="middle" fill="#ffffff" fill-opacity=".07" stroke="none" font-family="Arial, sans-serif">&#8377;</text>
<rect x="140" y="30" width="10" height="22"/><rect x="156" y="18" width="10" height="34"/><rect x="172" y="8" width="10" height="44"/>
<path d="M30 150 L55 128 L78 144 L100 118"/>
<circle cx="160" cy="160" r="22"/><path d="M160 160 L160 138 M160 160 L178 172"/>
<rect x="100" y="190" width="40" height="24" rx="5"/>
</svg>"""

CSS = """
.stApp{background:url("__PATTERN__"),linear-gradient(135deg,#0b1f2a 0%,#12394a 50%,#1b4f63 100%);background-attachment:fixed;}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stSidebar"]{background:rgba(8,22,30,.92);border-right:1px solid rgba(255,255,255,.08);}
[data-testid="stMetric"],[data-testid="stPlotlyChart"],[data-testid="stExpander"]{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:14px;}
[data-testid="stForm"]{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:20px;}
.stButton>button,.stFormSubmitButton>button{background:linear-gradient(90deg,#00c9a7,#4b6cb7);color:#fff;border:0;border-radius:10px;font-weight:600;}
.stButton>button:hover,.stFormSubmitButton>button:hover{filter:brightness(1.12);color:#fff;}
.hero{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:20px 30px;margin-bottom:18px;border-radius:20px;background:linear-gradient(120deg,rgba(0,201,167,.25),rgba(75,108,183,.25));border:1px solid rgba(255,255,255,.15);}
.hero h1{margin:0;padding:0;font-size:2rem;}
.hero p{margin:.3rem 0 0;opacity:.85;}
.hero img{height:105px;}
.hero.big{flex-direction:column-reverse;text-align:center;padding:30px;}
.hero.big img{height:250px;}
.hero.big h1{font-size:2.4rem;}
.chips span{display:inline-block;margin:8px 6px 0;padding:6px 14px;border-radius:999px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);font-size:.9rem;}
"""


def apply_style():
    st.markdown(f"<style>{CSS.replace('__PATTERN__', _uri(PATTERN))}</style>", unsafe_allow_html=True)


def banner(title, subtitle="", big=False, chips=()):
    chip_html = "".join(f"<span>{c}</span>" for c in chips)
    chip_block = f'<div class="chips">{chip_html}</div>' if chips else ""
    st.markdown(
        f'<div class="hero{" big" if big else ""}"><div><h1>{title}</h1><p>{subtitle}</p>{chip_block}</div>'
        f'<img src="{_uri(HERO)}"/></div>',
        unsafe_allow_html=True)
