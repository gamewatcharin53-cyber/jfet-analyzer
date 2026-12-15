# Validation — Lab 05 JFET Analyzer

ทดสอบด้วยการรันจริงจากโปรเจกต์ `jfet-analyzer` (Python + matplotlib)
คำสั่งหลัก: `python main.py`
วันที่ตรวจ: 2026-12-15

## สรุปผลตรวจ (อย่างน้อย 4 cases)

| Case | Input / เงื่อนไข | Expected (คำนวณอ้างอิง) | Observed (ผลโปรแกรม) | PASS/FAIL |
|---|---|---|---|---|
| J1 (Transfer) | `IDSS=8 mA, VP=-4 V, VGS=0 V` | `ID = IDSS = 8 mA` | `VGS=0.00 V -> ID=8.0000 mA, status=valid` | PASS |
| J3 (Transfer) | `IDSS=8 mA, VP=-4 V, VGS=-2 V` | `ID = 2 mA` (Shockley) | `VGS=-2.00 V -> ID=2.0000 mA, status=valid` | PASS |
| J4 (Self-bias ปกติ) | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | รากฟิสิกส์ `IDQ=2 mA, VGSQ=-2 V, VDS=9 V`; `VDS >= VGS-VP` | `Status=valid, IDQ=2 mA, VGSQ=-2 V, VDS=9 V, Note: Valid Q-point... (VDS >= VGS-VP = 2 V)` | PASS |
| J5 (Self-bias warning) | เปลี่ยนจาก J4 เป็น `VDD=6 V` (ค่าอื่นเดิม) | `IDQ=2 mA, VGSQ=-2 V` แต่ `VDS=0 V < 2 V` => ต้องเตือน model not applicable | `Status=warning, IDQ=2.0 mA, VGSQ=-2.0 V, VDS=0.0 V, WARNING: model not applicable. VDS (0 V) < VGS-VP (2 V)...` | PASS |

## Manual calculation (Transfer) — J3

สูตร Shockley (N-channel, ช่วง `VP <= VGS <= 0`):

`ID = IDSS * (1 - VGS/VP)^2`

แทนค่า: `IDSS=8 mA, VP=-4 V, VGS=-2 V`

- `VGS/VP = (-2)/(-4) = 0.5`
- `1 - VGS/VP = 1 - 0.5 = 0.5`
- `(0.5)^2 = 0.25`
- `ID = 8 * 0.25 = 2 mA`

ผลคำนวณมือ = `2 mA` ตรงกับผลโปรแกรม `2.0000 mA` (PASS)

## Manual calculation (Self-bias) — J4

สมการที่ใช้:
- `VGS = -ID * RS` (เพราะ `VG≈0`, `VS=ID*RS`)
- `ID = IDSS * (1 - VGS/VP)^2`
- `VDS = VDD - ID*(RD + RS)`

แทนค่า: `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V`

1. แทน `VGS = -ID*RS = -ID*1 = -ID`
2. แทนใน Shockley:
   `ID = 8 * (1 - (-ID)/(-4))^2 = 8 * (1 - ID/4)^2`
3. กระจาย:
   `ID = 8 * (1 - ID/2 + ID^2/16) = 8 - 4ID + ID^2/2`
4. จัดรูป:
   `ID^2/2 - 5ID + 8 = 0`
   `ID^2 - 10ID + 16 = 0`
5. แก้สมการกำลังสอง:
   `ID = (10 ± sqrt(100 - 64)) / 2 = (10 ± 6) / 2`
   ได้ `ID = 8 mA` หรือ `ID = 2 mA`
6. ตรวจรากทางฟิสิกส์ (`VP <= VGS <= 0`):
   - `ID=8 mA` => `VGS = -8 V` แต่ `VP=-4 V` ดังนั้น `VGS < VP` (ไม่ใช่รากฟิสิกส์) → ตัดทิ้ง
   - `ID=2 mA` => `VGS = -2 V` อยู่ในช่วง `-4 <= -2 <= 0` → ใช้รากนี้
7. คำนวณ `VDS`:
   `VDS = VDD - ID*(RD+RS) = 15 - 2*(2+1) = 15 - 6 = 9 V`
8. ตรวจเงื่อนไข saturation:
   `VGS - VP = -2 - (-4) = 2 V`
   `VDS = 9 V >= 2 V` => ผ่าน (อยู่ในช่วงโมเดลที่สมมติ)

ผลคำนวณมือ: `IDQ=2 mA, VGSQ=-2 V, VDS=9 V` (valid) ตรงกับโปรแกรม (PASS)

## หมายเหตุ J5 (warning case)

ใช้ค่าจาก J4 แต่เปลี่ยน `VDD=6 V`:
- `IDQ=2 mA, VGSQ=-2 V` (เหมือนเดิม เพราะ self-bias DC ไม่ขึ้นกับ VDD)
- `VDS = 6 - 2*(2+1) = 0 V`
- เงื่อนไข saturation: `VDS >= VGS-VP` => `0 >= 2` ไม่ผ่าน
- ผลที่ถูกต้อง: โปรแกรมต้องเตือน `model not applicable` ไม่ใช่รายงานว่าเป็น Q-point ที่เชื่อถือได้ — โปรแกรมแสดง warning ตามคาด (PASS)