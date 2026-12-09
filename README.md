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

Laptop-only pages: `/qr` (QR code for the room) and `/log` (last 50 decisions).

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
