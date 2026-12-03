#!/usr/bin/env bash
# VPS Audit Kit v1.0 — 一键体检：这台 VPS 到底能不能用？
# 检测：出口IP/地理、币安fapi(451)、OpenAI/Gemini/Claude可达、Cloudflare loc(送中)、系统/BBR/安全基线
set -u
echo "=== VPS AUDIT $(date -u +%FT%TZ) ==="
echo "-- System --"; uname -a; grep -E '^(NAME|VERSION)=' /etc/os-release 2>/dev/null; echo "CPU:$(nproc) MEM:$(free -m|awk '/Mem/{print $2}')MB Disk:$(df -h /|tail -1|awk '{print $2}')"
echo "BBR: $(sysctl -n net.ipv4.tcp_congestion_control 2>/dev/null || echo unknown)"
echo "-- Egress identity --"
curl -s --max-time 10 https://www.cloudflare.com/cdn-cgi/trace | grep -E '^(ip|loc|colo)='
curl -s --max-time 10 https://ipinfo.io/json | head -c 400; echo
echo "-- Binance Futures (451 = region blocked) --"
code=$(curl -s -o /tmp/fapi.out -w '%{http_code}' --max-time 10 'https://fapi.binance.com/fapi/v1/ping'); echo "fapi ping HTTP $code"
code2=$(curl -s -o /tmp/fapi2.out -w '%{http_code}' --max-time 10 'https://fapi.binance.com/fapi/v1/ticker/price?symbol=BTCUSDT'); echo "fapi BTC price HTTP $code2 : $(head -c 120 /tmp/fapi2.out)"
echo "-- AI reachability --"
for u in https://api.openai.com/v1/models https://generativelanguage.googleapis.com/v1beta/models https://api.anthropic.com/v1/messages https://gemini.google.com; do printf "%s -> HTTP %s\n" "$u" "$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$u")"; done
echo "-- Verdict hints --"
grep -q '"price"' /tmp/fapi2.out && echo "BINANCE: OK (real price returned)" || echo "BINANCE: BLOCKED/FAIL (no real price - likely 451)"
loc=$(curl -s --max-time 8 https://www.cloudflare.com/cdn-cgi/trace | awk -F= '/^loc=/{print $2}'); [ "$loc" = "CN" ] && echo "GEO: loc=CN - 疑似送中" || echo "GEO: loc=$loc"
echo "=== END ==="
