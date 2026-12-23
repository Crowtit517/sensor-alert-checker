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
