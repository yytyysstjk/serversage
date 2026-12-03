#!/usr/bin/env python3
"""ServerSage: reads a vps-audit.sh report and produces a plain-language verdict + fix plan."""
import sys, re
t = open(sys.argv[1], encoding='utf-8', errors='ignore').read() if len(sys.argv)>1 else sys.stdin.read()
out = []

# --- Binance Futures ---
if re.search(r'HTTP 451|restricted location', t): out.append("❌ Binance Futures: region-blocked (HTTP 451) — this machine cannot be used for futures trading. Change region; don't try to tunnel around the block.")
if '"price"' in t: out.append("✅ Binance Futures: real price returned — usable.")

# --- Geolocation ---
if re.search(r'loc=CN', t): out.append("⚠️ Geolocation: loc=CN — this IP is geolocated to mainland China wherever the server actually sits; Gemini and YouTube Premium will likely treat you as a mainland user.")
_m = re.search(r'loc=([A-Z]{2})', t)
if _m: out.append(f"Geolocation: loc={_m.group(1)}")

# --- AI reachability ---
# audit.sh probes each AI endpoint WITHOUT credentials, so the "healthy" reply is
# the auth wall, not a 200: OpenAI/Claude answer 401, Claude's POST-only endpoint
# answers a GET probe with 405, and the Gemini API answers 403 (key required).
# A 403 from OpenAI instead means an unsupported country / flagged IP, and
# HTTP 000 means the connection never completed (timeout / DNS / blocked).
def ai_line(host, name, code):
    if code == '000':
        return f"❌ {name}: unreachable (HTTP 000 — connection failed or timed out from this IP; likely network-blocked or DNS interference)."
    n = int(code)
    if host == 'api.openai.com':
        if n in (200, 401):
            note = "real response." if n == 200 else "API key required, the expected reply without credentials."
            return f"✅ {name}: reachable (HTTP {n} — {note})"
        if n == 403:
            return f"❌ {name}: refused (HTTP 403) — OpenAI answers unsupported countries and flagged IPs this way; this IP cannot use OpenAI."
    elif host == 'generativelanguage.googleapis.com':
        if n in (200, 400, 403):
            return f"✅ {name}: reachable (HTTP {n} — endpoint answered; an API key is required to actually call it)."
    elif host == 'api.anthropic.com':
        if n in (200, 401, 405):
            note = {200: "real response.", 401: "API key required, the expected reply without credentials.",
                    405: "endpoint answered — it only accepts POST, so a GET probe gets 405."}[n]
            return f"✅ {name}: reachable (HTTP {n} — {note})"
        if n == 403:
            return f"❌ {name}: refused (HTTP 403) — IP flagged or region-restricted by Anthropic."
    elif host == 'gemini.google.com':
        if n in (200, 301, 302):
            return f"✅ {name}: reachable (HTTP {n})."
        if n == 403:
            return f"❌ {name}: refused (HTTP 403) — IP flagged or region-restricted by Google."
    return f"⚠️ {name}: HTTP {n} — endpoint answered with an unusual status; verify manually."

AI_SERVICES = [('api.openai.com', 'OpenAI API'),
               ('generativelanguage.googleapis.com', 'Gemini API'),
               ('api.anthropic.com', 'Claude API'),
               ('gemini.google.com', 'Gemini (web)')]
probes = {}
for _u, _c in re.findall(r'(https?://[^\s]+) -> HTTP (\d{3})', t):
    probes[re.sub(r'^https?://', '', _u).split('/')[0]] = _c
for host, name in AI_SERVICES:
    if host in probes: out.append(ai_line(host, name, probes[host]))

# --- TCP baseline ---
if 'cubic' in t: out.append("ℹ️ BBR not enabled (current congestion control: cubic) — enabling BBR can noticeably improve cross-border speeds during peak hours.")
print("\n".join(out) if out else "No key signals recognized — please make sure the input is the complete output of vps-audit.sh.")
