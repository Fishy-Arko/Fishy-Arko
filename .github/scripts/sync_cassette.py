"""Regenerate assets/cassette-player.svg from music/tracks.json."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRACKS_PATH = ROOT / "music" / "tracks.json"
SVG_PATH = ROOT / "assets" / "cassette-player.svg"

DEFAULT_COLORS = ["#0284c7", "#7C3AED", "#0D9488", "#2563EB", "#D97706", "#6D28D9"]


def truncate(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def render_svg(tracks: list[dict]) -> str:
    if not tracks:
        tracks = [
            {
                "title": "Add tracks in music/tracks.json",
                "artist": "Apratim Nandy",
                "file": "../music/your-song.mp3",
                "duration": "--:--",
                "color": "#0284c7",
            }
        ]

    lead = tracks[0]
    lead_title = html.escape(truncate(str(lead.get("title", "Untitled")), 28))
    lead_artist = html.escape(truncate(str(lead.get("artist", "Apratim Mix")), 26))
    lead_ext = Path(str(lead.get("file", "song.mp3"))).suffix.lstrip(".").upper() or "MP3"

    track_rows: list[str] = []
    for idx, t in enumerate(tracks[:6]):
        y_box = 66 + idx * 32
        y_text = 85 + idx * 32
        y_icon = 74 + idx * 32
        y_icon_txt = 84.5 + idx * 32
        num = f"{idx + 1:02d}"
        title = html.escape(truncate(str(t.get("title", "Untitled")), 26))
        artist = str(t.get("artist", "")).strip()
        label = f"{title} — {html.escape(truncate(artist, 12))}" if artist else title
        label = truncate(label, 31)
        dur = html.escape(str(t.get("duration", "--:--")))
        color = html.escape(str(t.get("color", DEFAULT_COLORS[idx % len(DEFAULT_COLORS)])))

        if idx == 0:
            track_rows.append(
                f'    <rect x="466" y="{y_box}" width="396" height="30" rx="6" fill="#0F172A" stroke="#1E293B"/>\n'
                f'    <text x="476" y="{y_text}" fill="#38BDF8" font-weight="700">❚❚ {num}</text>\n'
                f'    <rect x="522" y="{y_icon}" width="14" height="14" rx="3" fill="{color}"/>\n'
                f'    <text x="529" y="{y_icon_txt}" text-anchor="middle" fill="#FFFFFF" font-size="8.5" font-weight="700">♪</text>\n'
                f'    <text x="546" y="{y_text}" fill="#F8FAFC" font-weight="700">{label}</text>\n'
                f'    <text x="850" y="{y_text}" text-anchor="end" fill="#38BDF8" font-size="11">{dur}</text>'
            )
        else:
            track_rows.append(
                f'    <text x="498" y="{y_text}" fill="#64748B">{num}</text>\n'
                f'    <rect x="522" y="{y_icon}" width="14" height="14" rx="3" fill="{color}"/>\n'
                f'    <text x="529" y="{y_icon_txt}" text-anchor="middle" fill="#FFFFFF" font-size="8.5" font-weight="700">♪</text>\n'
                f'    <text x="546" y="{y_text}" fill="#CBD5E1">{label}</text>\n'
                f'    <text x="850" y="{y_text}" text-anchor="end" fill="#64748B" font-size="11">{dur}</text>'
            )

    eq_heights = [14, 22, 34, 18, 42, 28, 16, 30, 48, 26, 38, 20, 14, 32, 50, 36, 22, 44, 26, 18, 34, 46, 28, 16, 36, 24, 42, 30, 18, 38, 52, 26, 34, 48, 24, 36]
    eq_classes = ["eq-a", "eq-b", "eq-c", "eq-d", "eq-e"]
    eq_bars = "\n".join(
        f'    <g transform="translate({46 + i * 22},0)"><rect x="0" y="-{h}" width="16" height="{h}" rx="2.5" fill="url(#eqGrad)" class="{eq_classes[i % 5]}"/></g>'
        for i, h in enumerate(eq_heights)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 390" width="100%" height="390">
  <defs>
    <linearGradient id="casShellBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1120"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="casDeckGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1F2937"/>
      <stop offset="100%" stop-color="#141B26"/>
    </linearGradient>
    <linearGradient id="tapeStripe" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0284C7"/>
      <stop offset="55%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#7C3AED"/>
    </linearGradient>
    <linearGradient id="eqGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#1D4ED8"/>
      <stop offset="60%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#00F5D4"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
      .reel-spin {{
        animation: spin 4.2s linear infinite;
        transform-origin: 0px 0px;
      }}
      .progress-fill {{
        animation: prog 8s ease-in-out infinite;
      }}
      .eq-a {{ animation: eqBounce 1.1s ease-in-out infinite; transform-origin: 0px 0px; }}
      .eq-b {{ animation: eqBounce 0.9s ease-in-out infinite 0.2s; transform-origin: 0px 0px; }}
      .eq-c {{ animation: eqBounce 1.3s ease-in-out infinite 0.4s; transform-origin: 0px 0px; }}
      .eq-d {{ animation: eqBounce 1.0s ease-in-out infinite 0.6s; transform-origin: 0px 0px; }}
      .eq-e {{ animation: eqBounce 1.2s ease-in-out infinite 0.1s; transform-origin: 0px 0px; }}
      @keyframes spin {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes prog {{
        0% {{ width: 28px; }}
        50% {{ width: 210px; }}
        100% {{ width: 295px; }}
      }}
      @keyframes eqBounce {{
        0%, 100% {{ transform: scaleY(0.38); opacity: 0.72; }}
        50% {{ transform: scaleY(1); opacity: 1; }}
      }}
    </style>
  </defs>

  <!-- Outer Dark Panel -->
  <rect width="900" height="390" rx="14" fill="url(#casShellBg)" stroke="#1E293B" stroke-width="1.5"/>

  <!-- Left Cassette Shell -->
  <rect x="44" y="34" width="388" height="248" rx="18" fill="url(#casDeckGrad)" stroke="#334155" stroke-width="1.6"/>
  <rect x="54" y="44" width="368" height="228" rx="13" fill="none" stroke="#0F172A" stroke-width="1.2"/>

  <!-- Cassette Label (Warm Cream Vintage Card) -->
  <rect x="66" y="56" width="344" height="150" rx="10" fill="#F3EDE0"/>
  <path d="M 66 66 Q 66 56 76 56 L 400 56 Q 410 56 410 66 L 410 86 L 66 86 Z" fill="url(#tapeStripe)"/>
  <rect x="80" y="64" width="16" height="14" rx="3" fill="#0F172A" fill-opacity="0.35"/>
  <text x="88" y="74.5" text-anchor="middle" fill="#F8FAFC" font-size="8.5" font-weight="700" class="mono">♫</text>
  <text x="104" y="75" fill="#F8FAFC" font-size="10.5" font-weight="700" letter-spacing="1.4" class="mono">SIDE A · DEV MIXTAPE</text>
  <text x="396" y="75" text-anchor="end" fill="#E0F2FE" font-size="9.5" letter-spacing="1" class="mono">@FISHY-ARKO</text>

  <!-- Artist & Mixtape Title -->
  <text x="82" y="114" fill="#0F172A" font-size="22" font-weight="800" class="sans">Apratim Nandy</text>
  <text x="82" y="133" fill="#475569" font-size="12.5" class="sans">Coding Sessions &amp; Favorites, 2026</text>

  <!-- Right Emblem Medallion -->
  <circle cx="370" cy="116" r="24" fill="#0F172A" stroke="#38BDF8" stroke-width="2.5"/>
  <text x="370" y="121" text-anchor="middle" fill="#00F5D4" font-size="13" font-weight="800" class="mono">&lt;AN/&gt;</text>

  <!-- Tape Window Cutout -->
  <rect x="112" y="148" width="252" height="46" rx="23" fill="#0F172A" stroke="#334155" stroke-width="1.5"/>
  <rect x="196" y="160" width="84" height="22" rx="4" fill="#1E293B"/>
  <line x1="204" y1="171" x2="272" y2="171" stroke="#38BDF8" stroke-width="1.5" stroke-opacity="0.5"/>

  <!-- Left Spinning Reel -->
  <g transform="translate(152, 171)">
    <g class="reel-spin">
      <circle cx="0" cy="0" r="15" fill="#1E293B" stroke="#E2E8F0" stroke-width="1.8"/>
      <circle cx="0" cy="0" r="5" fill="#0B1120"/>
      <line x1="-11" y1="0" x2="11" y2="0" stroke="#F8FAFC" stroke-width="2"/>
      <line x1="0" y1="-11" x2="0" y2="11" stroke="#F8FAFC" stroke-width="2"/>
      <line x1="-8" y1="-8" x2="8" y2="8" stroke="#94A3B8" stroke-width="1.5"/>
      <line x1="-8" y1="8" x2="8" y2="-8" stroke="#94A3B8" stroke-width="1.5"/>
    </g>
  </g>

  <!-- Right Spinning Reel -->
  <g transform="translate(324, 171)">
    <g class="reel-spin">
      <circle cx="0" cy="0" r="15" fill="#1E293B" stroke="#E2E8F0" stroke-width="1.8"/>
      <circle cx="0" cy="0" r="5" fill="#0B1120"/>
      <line x1="-11" y1="0" x2="11" y2="0" stroke="#F8FAFC" stroke-width="2"/>
      <line x1="0" y1="-11" x2="0" y2="11" stroke="#F8FAFC" stroke-width="2"/>
      <line x1="-8" y1="-8" x2="8" y2="8" stroke="#94A3B8" stroke-width="1.5"/>
      <line x1="-8" y1="8" x2="8" y2="-8" stroke="#94A3B8" stroke-width="1.5"/>
    </g>
  </g>

  <!-- Now Playing Bar -->
  <text x="68" y="226" fill="#10B981" font-size="10" font-weight="700" letter-spacing="1.4" class="mono">▶ NOW PLAYING</text>
  <text x="68" y="244" fill="#F8FAFC" font-size="13.5" font-weight="700" class="sans">{lead_title}</text>
  <text x="406" y="244" text-anchor="end" fill="#94A3B8" font-size="10.5" class="mono">{lead_artist} · {lead_ext}</text>

  <!-- Progress Bar -->
  <rect x="68" y="254" width="338" height="4.5" rx="2.25" fill="#0F172A"/>
  <rect x="68" y="254" width="120" height="4.5" rx="2.25" fill="#38BDF8" class="progress-fill"/>

  <!-- Bottom Cassette Screw Holes -->
  <circle cx="96" cy="270" r="4" fill="#0B1120"/>
  <circle cx="176" cy="270" r="4" fill="#0B1120"/>
  <circle cx="300" cy="270" r="4" fill="#0B1120"/>
  <circle cx="380" cy="270" r="4" fill="#0B1120"/>

  <!-- Right Side Tracklist -->
  <text x="476" y="54" fill="#10B981" font-size="11.5" font-weight="700" letter-spacing="2.2" class="mono">TRACKLIST</text>
  <text x="854" y="54" text-anchor="end" fill="#475569" font-size="10.5" class="mono">{len(tracks)} TRACK{"S" if len(tracks) != 1 else ""}</text>

  <g class="mono" font-size="12.5">
{chr(10).join(track_rows)}
  </g>

  <text x="476" y="276" fill="#64748B" font-size="10.5" class="mono">Synced from music/tracks.json · click to stream on Audio Deck</text>

  <!-- Animated Equalizer Spectrum -->
  <g transform="translate(0, 354)">
{eq_bars}
  </g>

  <text x="46" y="375" fill="#64748B" font-size="10.5" class="mono">equalizer: interactive audio deck · side A</text>
  <text x="832" y="375" text-anchor="end" fill="#64748B" font-size="10.5" class="mono">fishy-arko.github.io</text>
</svg>
'''


def main() -> int:
    data = json.loads(TRACKS_PATH.read_text(encoding="utf-8"))
    tracks = data.get("tracks", [])
    SVG_PATH.write_text(render_svg(tracks), encoding="utf-8")
    print(f"Synced {len(tracks)} track(s) into {SVG_PATH.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
