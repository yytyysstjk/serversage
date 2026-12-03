# ServerSage — AI VPS Audit Agent (SLAY HACKS 2026 entry)
Problem: beginners buy a VPS, then discover it is region-blocked for the services they need (exchange APIs return 451, AI services geo-blocked, IPs mis-geolocated). Existing guides are 5,000-word forum posts.
Solution: one audit script + an interpreter that turns raw output into a plain-language verdict and fix plan.
Status: audit script verified on 2 real machines (US egress -> 451 blocked; Taiwan -> real BTC price, loc=TW). Interpreter verified on both real reports.
