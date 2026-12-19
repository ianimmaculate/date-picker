from __future__ import annotations

import zlib
from html import escape

PALETTES = ("cat-tuxedo", "cat-lilac", "cat-ginger", "cat-mint")


def cartoon_cat_html(text: str, width: int = 520) -> str:
    """Return a locally drawn animated cartoon cat with an escaped speech bubble."""
    palette = PALETTES[zlib.crc32(text.encode()) % len(PALETTES)]
    caption = escape(text)
    return f"""
<div class="cartoon-cat-card {palette}" style="--cat-width: {max(180, min(width, 1120))}px"
     role="img" aria-label="Animated cartoon cat saying: {caption}">
  <div class="cartoon-cat-bubble">{caption}</div>
  <svg class="cartoon-cat-art" viewBox="0 0 520 300" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M0 248 Q120 225 245 250 T520 242 V300 H0Z" fill="#ffffff70"/>
    <g class="cartoon-cat-sparkle" fill="#fff">
      <path d="M405 55l5 13 13 5-13 5-5 13-5-13-13-5 13-5z"/>
      <path d="M105 126l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/>
    </g>
    <g class="cartoon-cat-body">
      <path class="cartoon-cat-tail" d="M343 220 Q426 238 411 174 Q405 145 380 160"
            fill="none" stroke="var(--cat-fur)" stroke-width="23" stroke-linecap="round"/>
      <ellipse cx="263" cy="220" rx="91" ry="57" fill="var(--cat-fur)"/>
      <ellipse cx="269" cy="227" rx="47" ry="37" fill="var(--cat-light)"/>
      <path d="M195 256q-3 18 21 18h29q12 0 9-13l-6-20m43 15q-3 18 20 18h27q12 0 8-13l-9-24"
            fill="var(--cat-light)" stroke="var(--cat-fur)" stroke-width="7" stroke-linecap="round"/>
      <path d="M202 127 195 66l52 34q21-8 43-2l46-39-1 67q18 22 13 54-7 58-78 58t-84-58q-4-30 16-53Z"
            fill="var(--cat-fur)" stroke="#2B2233" stroke-width="7" stroke-linejoin="round"/>
      <path d="m210 91 29 18-31 13zm107 0-28 20 30 10z" fill="var(--cat-light)"/>
      <ellipse class="cartoon-cat-blink" cx="239" cy="150" rx="7" ry="11" fill="#2B2233"/>
      <ellipse class="cartoon-cat-blink" cx="301" cy="150" rx="7" ry="11" fill="#2B2233"/>
      <path d="m264 166 10 0-5 7z" fill="var(--cat-accent)"/>
      <path d="M269 173q-8 12-17 2m17-2q8 12 17 2" fill="none" stroke="#2B2233" stroke-width="4" stroke-linecap="round"/>
      <path d="m233 168-37-6m38 14-37 5m101-13 37-6m-38 14 37 5"
            fill="none" stroke="var(--cat-light)" stroke-width="3" stroke-linecap="round"/>
      <path d="M247 108q22 15 44 0" fill="none" stroke="var(--cat-light)" stroke-width="8" stroke-linecap="round"/>
    </g>
  </svg>
</div>
"""
