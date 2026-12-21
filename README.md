# ServerSage — Know Before You Buy: VPS Truth-Teller

**Paste a 60-second self-test report from any cheap VPS, and ServerSage tells you in plain words whether it can actually reach Binance, OpenAI, Gemini and Claude — before you waste a year of prepaid fees.**

## The problem
Beginners buy a VPS for a year, then discover it is useless for what they bought it for:
exchange APIs return HTTP 451 (region-blocked), AI services geo-block the IP, or the IP is
mis-geolocated to a country the server isn't in. The existing "guides" are 5,000-word forum posts.

## How it works (zero install, zero account)
1. Run `audit.sh` on the VPS (or ask the seller for its output before buying).
2. Paste the report into `interpret.py`.
3. Get a plain-language verdict per service, plus a concrete fix plan.

The interpreter knows the traps: a healthy no-credential probe is an *auth wall*, not a 200 —
OpenAI/Claude answer 401, Claude's POST-only endpoint answers a GET with 405, Gemini answers
403 (key required). A 403 from OpenAI instead means unsupported country / flagged IP, and
HTTP 000 means the connection never completed. ServerSage reads those codes correctly so
beginners don't mistake "reachable" for "blocked" or vice versa.

## Verified on real machines
- **US egress**: Binance Futures ❌ HTTP 451 region-blocked; Gemini web unreachable.
- **Taiwan**: Binance Futures ✅ real price returned; OpenAI / Gemini / Claude all reachable; loc=TW.

Sample reports and interpreter output are in `sample-reports/` — try it yourself:
`python3 interpret.py sample-reports/sample-report-us-blocked.txt`
