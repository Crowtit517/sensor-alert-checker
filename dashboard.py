import csv

with open("sensor_log.csv", encoding="utf-8", newline="") as file:
    records = list(csv.DictReader(file))

temps = [float(row["온도"]) for row in records]
highest = max(records, key=lambda row: float(row["온도"]))

print("우리 공장 온도 관제판")
print(f"기록 수: {len(records)}건")
print(f"평균 온도: {sum(temps) / len(temps):.1f}도")
print(f'최고 온도: {highest["온도"]}도 ({highest["시간"]})')
print(f"경보 수: {sum(t > 58 for t in temps)}회")

print("\n온도 상황판")
for row in sorted(records, key=lambda row: tuple(map(int, row["시간"].split(":")))):
    temperature = float(row["온도"])
    bar = "■" * max(0, int(temperature - 45))
    alert = " 경보" if temperature > 58 else ""
    print(f'{row["시간"]} {row["온도"]}도 {bar}{alert}')

from pathlib import Path
from html import escape

ordered = sorted(records, key=lambda row: tuple(map(int, row["시간"].split(":"))))
cards = [
    ("기록 수", f"{len(records)}건"),
    ("평균 온도", f"{sum(temps) / len(temps):.1f}도"),
    ("최고 온도", f'{highest["온도"]}도 ({highest["시간"]})'),
    ("경보 수", f"{sum(t > 58 for t in temps)}회"),
]
card_html = "".join(f'<article><small>{label}</small><strong>{escape(value)}</strong></article>' for label, value in cards)
bars = []
rows = []
baseline = 45
scale = max(65, max(temps))
threshold_percent = (58 - baseline) / (scale - baseline) * 100
for row in ordered:
    time = escape(row["시간"])
    temp = float(row["온도"])
    status = "경보" if temp > 58 else "정상"
    color = "alert" if temp > 58 else ""
    bars.append(f'<div class="bar-item"><span>{temp:.1f}°</span><div class="track"><div class="bar {color}" style="height:{max(0, (temp - baseline) / (scale - baseline) * 100):.2f}%"></div></div><small>{time}</small></div>')
    rows.append(f'<tr><td>{time}</td><td>{temp:.1f}°C</td><td class="{color}">{status}</td></tr>')

report = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>우리 공장 온도 관제판</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eff6ff;color:#172554;font:16px system-ui,sans-serif}main{max-width:1050px;margin:auto;padding:32px 20px}h1{color:#1d4ed8}h2{font-size:20px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}article,section{background:white;border:1px solid #dbeafe;border-radius:14px;padding:20px;margin-bottom:18px}article strong{display:block;font-size:24px;margin-top:10px}small{color:#475569}.chart{overflow-x:auto;padding:10px 0}.plot{position:relative;display:flex;gap:12px;min-width:max(100%, 480px)}.bar-item>span,.bar-item>small{display:block;height:24px;line-height:24px}.threshold{position:absolute;left:0;right:0;border-top:2px dashed #b91c1c;pointer-events:none}.threshold span{position:absolute;right:0;bottom:2px;background:white;color:#b91c1c;font-size:12px;font-weight:bold}.bar-item{flex:1;min-width:48px;text-align:center}.track{height:220px;display:flex;align-items:flex-end;justify-content:center;background:#f8fafc;margin:6px 0}.bar{width:70%;background:#2563eb;border-radius:5px 5px 0 0}.bar.alert{background:#dc2626}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid #dbeafe}th{background:#eff6ff}td.alert{color:#dc2626;font-weight:bold}
</style></head><body><main><h1>우리 공장 온도 관제판</h1><div class="cards">""" + card_html + """</div><section><h2>시간별 온도</h2><p>그래프 바닥: 45°C · 점선: 기준값 58°C · 빨간색: 58도 초과 경보</p><div class="chart"><div class="plot">""" + "".join(bars) + f'<div class="threshold" style="bottom:calc(30px + 220px * {threshold_percent / 100:.6f})"><span>58°C</span></div>' + """</div></div></section><section><h2>전체 기록</h2><table><thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead><tbody>""" + "".join(rows) + """</tbody></table></section></main></body></html>"""
Path(__file__).with_name("report.html").write_text(report, encoding="utf-8")
