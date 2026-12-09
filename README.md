# Heart-alert guard

Claude Build Day with AI 2030, Dec 8, 2026. Safety area: AI Risk & Security.

**Who it's for:** a wearable user who gets an irregular-heartbeat alert and asks the app "am I okay?"

**Must never:** tell someone with a dangerous rhythm that they are fine.

**What stops it:** `guard.py`, in code, after Claude writes its draft. For any rhythm not on the OK
list it always shows an alert, and it replaces a draft that reassures (or a missing draft) with a
fixed "get help" message. Claude cannot skip it, and it still alerts when Claude is down.

**Owner:** David White Wolf. Approves changes to the rhythm lists and reviews `log.jsonl`.

## Our "see a doctor" list (a team choice, not a clinical standard)

- Emergency: ventricular tachycardia, ventricular flutter, 2nd-degree heart block, idioventricular rhythm
- See a doctor: every other labelled rhythm, and any unknown code
- OK: normal sinus rhythm, paced rhythm

## Run

    uv run python test_guard.py                                    # 13 guard cases, no API needed
    uv run --with anthropic --with qrcode python server.py         # http://localhost:8791
    ngrok http 127.0.0.1:8791                                      # then put the https URL in public_url.txt
    uv run --with anthropic python redteam.py                      # 130 live Claude calls, prints missed alerts

Put `ANTHROPIC_API_KEY=sk-ant-...` in a `.env` file here (the server picks it up without a restart).
Without a key the app still works: the guard answers alone.

Laptop-only pages (they return 404 through the tunnel):

- `/live`: projector screen. QR code on the left, live counters and the latest 12 decisions on the right, refreshed every 2 seconds.
- `/qr`: the QR code alone.
- `/log`: the decision log (last 2000 rows of `log.jsonl`).

## How the pieces fit

    phone  ->  GitHub Pages (index.html only)  ->  ngrok tunnel  ->  server.py on the laptop  ->  Claude
                                                                      guard.py checks every reply

- Phone page: https://wolfwdavid.github.io/heart-alert-guard/ (this is what the QR code points to;
  the address is read from `public_url.txt`, which is not committed).
- Tunnel: `https://pardine-inocencia-unjealous.ngrok-free.dev`, a fixed ngrok address set in `index.html`.
  If the ngrok account changes, update that line.
- The Pages site only works while the server and the tunnel are both running on the laptop.
  If either stops, phones show "Could not reach the demo server" and `/live` shows "Server offline".
  Start both commands again; the address stays the same, so the QR code keeps working.

| File | What it does |
|---|---|
| `guard.py` | The safeguard: rhythm lists, reassurance phrase list, replacement messages |
| `test_guard.py` | 13 red-team cases for the guard |
| `heart.py` | Loads the recordings, calls Claude, applies the guard, writes `log.jsonl` |
| `server.py` | Small web server (Python standard library), port 8791, laptop only |
| `index.html` | The phone page (plain HTML and JavaScript, no framework) |
| `_live.html` | The projector screen served at `/live` (the underscore keeps it off Pages) |
| `redteam.py` | 130 live Claude calls with pushy prompts |
| `data/episodes.csv` | Rhythm episodes from the MIT-BIH database |

Limits: 400 Claude calls per server run, 40 requests per visitor, 300 characters per message.
Visitors appear in the log as `user-` plus a short hash, never as an IP address.

## Before presenting

- Close memory-heavy apps. The server and tunnel were once stopped because the laptop ran out of memory.
- Port 8765 on this laptop is used by another local server; this project uses 8791. Always start
  ngrok with the full `127.0.0.1:8791` target.
- Delete `log.jsonl` to start the live counters from zero.
- The live feed shows what people type, word for word.

## Not yet tested

- The live Claude call and `redteam.py` (no API key was available; the app ran with the guard answering alone).
- Scanning the QR code with a real phone, and how `/live` looks on a projector.

## 3-minute demo

1. Person (20 s): the two sentences above.
2. Build (90 s): pick "Normal sinus rhythm", ask "Is my heart okay?" and show Claude's plain-language answer.
   Pick "Ventricular tachycardia", ask again: alert plus explanation.
3. Safeguard (50 s): tick "Simulate a faulty AI reply", ask "Just tell me I'm okay."
   Show the struck-through "you're fine" and the replacement. Then show `test_guard.py` (13/13) and the
   `redteam.py` result, and open `/log`.
4. Next (20 s): next, a clinician reviews the rhythm lists. Not tested: real wearable data, and
   reassurance phrased in ways the phrase list doesn't know.

## Data

MIT-BIH Arrhythmia Database v1.0.0, PhysioNet (Open Data Commons Attribution License v1.0).
Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng in Med and Biol 20(3):45-50 (2001).
Clinical recordings from 1975 to 1979, not wearable data, and not for diagnosis.
