# Lab 05 — JFET Analyzer Ideas

## Before AI

### ผู้ใช้
- นายวัชรินทร์ บุราคร (B6828974) นักศึกษาวิศวกรรมไฟฟ้า ปี 2 ที่ต้องการใช้โปรแกรมช่วยคำนวณและตรวจคำตอบเรื่อง JFET ที่ทำเอง

### ปัญหา
- ตอนคำนวณ Transfer Characteristic และจุดทำงาน Self-bias ของ N-channel JFET ต้องแทนค่าหลายขั้น และต้องคอยเช็กช่วงการทำงานกับหน่วย ถ้าคิดมือพลาด เช่น ลืมแปลงหน่วยหรือเลือกรากผิด จะได้ค่า Q-point ที่นำไปใช้ไม่ได้

### รูปแบบโปรแกรมที่เลือก
- Python script (รันผ่าน CLI) และใช้ `matplotlib` แสดงกราฟ Transfer Curve

### Input ที่โปรแกรมต้องรับ
- `IDSS` (mA), `VP` (V, ค่าลบสำหรับ N-channel)
- ช่วง `VGS` สำหรับสร้างกราฟ transfer
- สำหรับ self-bias: `VDD` (V), `RD` (kΩ), `RS` (kΩ)

### Output ที่ต้องแสดง
- ตารางค่า `VGS` กับ `ID` และกราฟ `ID (mA)` vs `VGS (V)`
- ค่า Q-point: `IDQ`, `VGSQ`, `VDSQ` พร้อมหน่วย
- สถานะผลลัพธ์: valid / cutoff / invalid input / warning (model not applicable)

### ข้อจำกัดและสิ่งที่ต้องระวังทาง Engineering
- ใช้เฉพาะ N-channel JFET และกำหนด `VP = VGS(off) < 0`
- สมการ Shockley `ID = IDSS(1 - VGS/VP)^2` ใช้ได้เฉพาะช่วง `VP <= VGS <= 0`; ถ้า `VGS <= VP` ให้เป็น cutoff, ถ้า `VGS > 0` หรือพารามิเตอร์ไม่สมเหตุสมผลให้แจ้ง error/warning
- หน่วยต้องใช้ให้ตรงกันทั้งระบบ (ใช้ `mA, kΩ, V`) 
- จุดทำงาน self-bias ต้องอยู่ในช่วงฟิสิกส์ (`VP <= VGS <= 0`) และต้องตรวจ `VDS >= VGS - VP` ถ้าไม่ผ่านให้เตือนว่าโมเดลไม่ครอบคลุม ไม่ใช่ Q-point ที่เชื่อถือได้

## ขอบเขตที่ฉันเลือก (Before AI)
- ชื่อโปรเจกต์: `jfet-analyzer`
- Problem statement: ผมต้องการทำโปรแกรม Python ขนาดเล็กสำหรับคำนวณและพล็อต Transfer Characteristic ของ N-channel JFET รวมถึงหาจุดทำงาน DC แบบ self-bias จากค่าที่ผู้ใช้ป้อน โดยโปรแกรมต้องแสดงหน่วยชัดเจน และแจ้งเตือนเมื่อค่าอยู่นอกช่วงที่โมเดล Shockley ใช้ได้ เพื่อให้เอาไปเทียบกับการคำนวณมือได้
- Minimum features ที่จะทำวันนี้:
  1. คำนวณและพล็อตกราฟ Transfer (`ID` vs `VGS`) จาก `IDSS`, `VP`
  2. คำนวณ Self-bias Q-point (`IDQ`, `VGSQ`, `VDSQ`) จาก `VDD`, `RD`, `RS`, `IDSS`, `VP`
  3. ตรวจ input/ช่วงโมเดล และแสดง warning เมื่ออยู่นอก saturation ที่สมมติ
- Out-of-scope: AC analysis, MOSFET, BJT, เว็บ/GUI, ngspice, Playwright, multi-stage amplifier
- เหตุผลที่เลือกขอบเขตนี้: ขอบเขตนี้ทำได้ในเวลา 1 คาบ, ตรงกับโจทย์ Lab 5, และแยกเป็นส่วน transfer กับ self-bias ทำให้ทดสอบและตรวจสมการได้ทีละส่วน

## AI Review
(ทบทวนหลังเขียน Before AI แล้ว — AI เป็นผู้ช่วยท้วง ไม่ใช่เจ้าของโปรเจกต์)

### ข้อเสนอ/คำถามจาก AI
1. **วิธีรับ input / แสดงผล (ambiguity):** ถ้ารันครั้งเดียวควรฝังค่าเริ่มต้นในโค้ดแล้วพิมพ์ตาราง+บันทึกกราฟ PNG (ทดสอบซ้ำง่ายใน 3 ชม.) หรือจะรับค่าจากผู้ใช้ตอนรัน? แนะนำแบบฝังค่าเริ่มต้น + ตาราง terminal + บันทึก `outputs/transfer_curve.png`
2. **จำนวนเคส self-bias ตอน demo:** ควรรันแค่เคสปกติ (VDD=15V) แล้วค่อยเปลี่ยนค่าเองตอน validation หรือรันเคสเตือน (VDD=6V) ให้เห็นด้วยเลย? แนะนำให้ชัดว่าตอน demo เอาเคสปกติก่อน
3. **ข้อควรระบุใน design (missing requirements/constraints):** invalid parameter (`IDSS<=0`, `VP>=0`, `VDD<=0`, `RD<0`, `RS<=0`) ต้อง error ชัดเจนและไม่คำนวณต่อ; transfer ใช้ช่วง `VP <= VGS <= 0` (สวีปทุก 0.5V), `VGS < VP` เป็น cutoff (`ID=0`), `VGS > 0` นอกขอบเขต; self-bias ต้องเลือกเฉพาะรากที่ `VP <= VGS <= 0` และตรวจ `VDS >= VGS - VP` ถ้าไม่ผ่านให้ `WARNING: model not applicable`

### สิ่งที่ฉันตัดสินใจ (รับ/ไม่รับ และเพราะอะไร)
1. **รับแบบ A**: ฝังค่าเริ่มต้นในโค้ด/ไฟล์ `main.py` แล้วรันครั้งเดียว แสดงตารางใน terminal และบันทึกกราฟที่ `outputs/transfer_curve.png` เพราะทดสอบซ้ำง่ายและเหมาะกับเวลาทำแลป
2. **รับ “เคสปกติก่อน”**: ตอนรัน demo ให้แสดง self-bias เคสปกติ (VDD=15V) ก่อน ส่วนเคส VDD=6V จะเปลี่ยนค่าเองตอนทำ validation เพื่อเช็ก warning
3. **รับข้อกำหนดความถูกต้องของโมเดล**: จะใส่การตรวจ input, ช่วง Shockley/cutoff, การเลือกรากที่อยู่ในช่วงฟิสิกส์, และ warning กรณีไม่ผ่านเงื่อนไข saturation เพราะเป็นจุดที่ทำให้คำตอบผิดได้ง่ายแม้โปรแกรมรันผ่าน
