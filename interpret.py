#!/usr/bin/env python3
"""ServerSage: reads a vps-audit.sh report and produces a plain-language verdict + fix plan."""
import sys, re
t = open(sys.argv[1], encoding='utf-8', errors='ignore').read() if len(sys.argv)>1 else sys.stdin.read()
out = []
if '451' in t: out.append("❌ 币安合约: 被地区封锁 (HTTP 451) — 这台机器不能做合约相关用途，换地区，别用代理硬绕。")
if '"price"' in t: out.append("✅ 币安合约: 返回真实价格，可用。")
if re.search(r'loc=CN', t): out.append("⚠️ 地理判定: loc=CN，疑似送中 — Gemini/YouTube Premium 可能不可用。")
if re.search(r'loc=([A-Z]{2})', t): out.append(f"地理判定: loc={re.search(r'loc=([A-Z]{2})', t).group(1)}")
if 'cubic' in t: out.append("ℹ️ 未开 BBR (当前 cubic)：可开启 BBR 改善跨境晚高峰体感。")
print("\n".join(out) if out else "未识别到关键信号，请确认输入是 vps-audit.sh 的完整输出。")
