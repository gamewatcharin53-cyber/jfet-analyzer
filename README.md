# jfet-analyzer

Lab 05 (ENG29 2121) — N-channel JFET Transfer Characteristic & Self-Bias (Python)

โปรแกรม Python ขนาดเล็กสำหรับ:
- คำนวณและพล็อต Transfer Characteristic (`ID` vs `VGS`) ด้วยสมการ Shockley
- คำนวณ Self-bias Q-point (`IDQ, VGSQ, VDS`) และตรวจช่วงการทำงานของโมเดล

> งานเดี่ยว Lab 05 (เริ่ม repo ใหม่ ไม่ต่อจาก BJT simulator)

## Requirements
- Python 3.x
- matplotlib
- flask

## Setup
```bash
python -m pip install matplotlib flask
```

## Run (Web UI - แนะนำ)
รันจากโฟลเดอร์โปรเจกต์:
```bash
python -m flask --app app run
```
แล้วเปิด `http://127.0.0.1:5000` กรอกค่าและกด **Calculate**

## Run (CLI)
```bash
python main.py
```
โปรแกรมจะคำนวณตาราง Transfer, บันทึกกราฟที่ `outputs/transfer_curve.png`, และแสดง Self-bias Q-point (เคสปกติ)

## Default Input (แก้ค่าได้ใน `main.py`)
- `IDSS = 8.0 mA`
- `VP = -4.0 V` (N-channel, `VGS(off) < 0`)
- `VDD = 15.0 V`
- `RD = 2.0 kOhm`
- `RS = 1.0 kOhm`

หน่วยที่ใช้ทั้งระบบ: `mA, kOhm, V`

## Example Output (ย่อ)
```text
=== JFET Transfer Characteristic (N-channel) ===
IDSS = 8.0 mA, VP = -4.0 V

VGS=-4.00 V -> ID=0.0000 mA (cutoff)
...
VGS=0.00 V  -> ID=8.0000 mA (valid)

Saved transfer curve plot: outputs\transfer_curve.png

=== Self-Bias Q-Point (N-channel JFET) ===
Status: valid
IDQ  = 2 mA
VGSQ = -2 V
VDS  = 9 V
Note: Valid Q-point in assumed saturation region (VDS >= VGS-VP = 2 V).
```

## Project Structure
```text
jfet-analyzer/
├── README.md
├── .gitignore
├── main.py
├── src/
│   ├── jfet_model.py    # transfer model + validation
│   └── self_bias.py     # self-bias solver + region check
├── docs/
│   ├── ideas.md         # Before AI + AI Review
│   ├── design.md        # requirements, architecture, approval
│   └── validation.md    # manual/observed verification cases
└── outputs/
    └── transfer_curve.png
```

## Notes / Model Limits
- ใช้ N-channel JFET และสมการ Shockley ในช่วง `VP <= VGS <= 0`
- `VGS < VP` ถือเป็น cutoff (`ID ~ 0`)
- `VGS > 0` หรือพารามิเตอร์ไม่สมเหตุสมผล จะถูกแจ้ง error/invalid
- Self-bias จะเลือกรากที่อยู่ในช่วงฟิสิกส์ (`VP <= VGS <= 0`) เท่านั้น
- ถ้า `VDS < VGS - VP` โปรแกรมจะแสดง warning `model not applicable` (ไม่ใช่ Q-point ที่เชื่อถือได้)

## Author
นายวัชรินทร์ บุราคร (B6828974)