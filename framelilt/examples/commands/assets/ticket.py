"""Generate a self-contained vector ticket page for our example, at 360 logical pixels."""
import subprocess
from pathlib import Path
base=Path(__file__).parent
for name, row_width in [('poster',456),('fixed',322)]:
    edge=19+row_width
    rings=''.join(f'<ellipse transform="translate(179 277) rotate({j*5}) scale({1-j*.021}) translate({j*1.15} 0)" rx="128" ry="74" />' for j in range(25))
    svg=f"""<svg width="360" height="680" viewBox="0 0 360 680" xmlns="http://www.w3.org/2000/svg">
    <rect width="360" height="680" fill="#faf9f5"/>
    <g font-family="Adwaita Sans" fill="#171716">
    <text x="19" y="45" font-weight="900" letter-spacing="-1" font-size="26">polar®</text>
    <text x="259" y="43" font-size="14">Shows　≡</text>
    <rect x="19" y="68" width="322" height="327" rx="7" fill="#ff5430"/>
    <text x="33" y="94" font-weight="700" font-size="10">LIVE SERIES　 /　04　　　　　　　　　　　　MAY 24</text>
    <text x="29" y="165" font-size="87" font-weight="850" letter-spacing="-6">Offset</text>
    <g fill="none" stroke="#171716" stroke-width="2.5">{rings}</g>
    <text x="19" y="446" font-size="35" letter-spacing="-1.5" font-weight="750">Offset Live</text>
    <text x="19" y="473" font-size="15" fill="#6d6d68">The Observatory · San Diego</text>
    <path d="M19 495H341M19 543H341" stroke="#ccc9bf"/>
    <text x="19" y="523" font-size="14" font-weight="600">Saturday, May 24</text>
    <text x="341" y="523" text-anchor="end" font-size="14">Doors 7 PM</text>
    <text x="19" y="602" font-size="29" font-weight="750">$32.00</text>
    <g transform="translate({edge-158} 565)"><rect width="158" height="55" rx="28" fill="#181917"/>
    <text x="79" y="34" font-weight="700" font-size="17" text-anchor="middle" fill="white">Get tickets　↗</text></g>
    <text x="180" y="650" text-anchor="middle" font-size="11" fill="#777">Secure checkout　 ·　 Mobile entry</text></g></svg>"""
    (base/f'{name}.svg').write_text(svg)
    subprocess.run(['rsvg-convert','-z','3',str(base/f'{name}.svg'),'-o',str(base/f'{name}.png')],check=True)
    print(name,'button starts at',edge-158,'ends at',edge,'overflow',max(0,edge-360))
