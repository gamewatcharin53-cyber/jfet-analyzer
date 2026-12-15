# Lab 05 — JFET Analyzer Ideas

## Before AI
(เขียนเองก่อนเปิด AI — ห้ามคัดลอกจาก AI ในส่วนนี้)

### ผู้ใช้
- นักศึกษา/ผู้เรียนวิชา Electronics ปี 2 ที่ต้องการตรวจคำตอบการคำนวณ JFET ด้วยตัวเอง

### ปัญหา
- การคำนวณ Transfer Characteristic และจุดทำงาน Self-bias ของ N-channel JFET ต้องแทนสมการหลายขั้นและเช็คช่วงการทำงานได้ยาก ถ้าคิดมือผิดที่หน่วยหรือเลือกรากผิดจะได้ Q-point ที่ใช้ไม่ได้

### Input ที่โปรแกรมต้องรับ
- `IDSS` (mA), `VP` (V, ค่าลบสำหรับ N-channel)
- `VGS` สำหรับคำนวณจุดบนกราฟ transfer (หรือช่วง VGS สำหรับพล็อต)
- สำหรับ self-bias: `VDD` (V), `RD` (kΩ), `RS` (kΩ)

### Output ที่ต้องแสดง
- ตาราง/ค่าของ `ID` เทียบ `VGS` และกราฟ Transfer `ID (mA)` vs `VGS (V)`
- ค่า Q-point: `IDQ`, `VGSQ`, `VDSQ` พร้อมหน่วย
- สถานะการทำงาน: valid / cutoff / invalid input / warning (model not applicable)

### ข้อจำกัดและสิ่งที่ต้องระวังทาง Engineering
- ใช้ N-channel JFET เท่านั้น และกำหนด `VP = VGS(off) < 0`
- สมการ Shockley ใช้ได้เฉพาะช่วง `VP <= VGS <= 0`; ถ้า `VGS <= VP` ให้ถือเป็น cutoff, ถ้า `VGS > 0` หรือพารามิเตอร์ไม่สมเหตุผลให้แจ้ง error/warning
- หน่วยต้องสอดคล้องกัน (เลือกใช้ mA, kΩ, V ทั้งระบบ) ห้ามคูณคนละหน่วยตรง ๆ
- จุดทำงาน self-bias ต้องเป็นรากที่อยู่ในช่วงฟิสิกส์ และต้องตรวจ `VDS >= VGS - VP` ถ้าไม่ผ่านให้เตือนว่าโมเดลไม่ครอบคลุม

## ขอบเขตที่ฉันเลือก (ร่างเองก่อน AI)
- ชื่อโปรเจกต์: `jfet-analyzer`
- Problem statement: ต้องการโปรแกรม Python ขนาดเล็กสำหรับคำนวณและแสดง Transfer Characteristic ของ N-channel JFET และหาจุดทำงาน DC แบบ self-bias จากค่าที่ผู้ใช้ป้อน โดยแสดงผลพร้อมหน่วยและแจ้งเตือนเมื่อค่านอกช่วงที่โมเดลใช้ได้ เพื่อให้ตรวจคำตอบด้วยมือได้สะดวก
- Minimum features ที่จะทำวันนี้:
  1. คำนวณ/พล็อตกราฟ Transfer (`ID` vs `VGS`) จาก `IDSS`, `VP`
  2. คำนวณ Self-bias Q-point (`IDQ`, `VGSQ`, `VDSQ`) จาก `VDD`, `RD`, `RS`, `IDSS`, `VP`
  3. ตรวจ input/ช่วงโมเดล และแสดง warning เมื่ออยู่นอก saturation ที่สมมติ
- Out-of-scope: AC analysis, MOSFET, BJT, เว็บ/GUI, ngspice, Playwright, multi-stage amplifier
- เหตุผลที่เลือกขอบเขตนี้: ทำได้ทันใน 1 คาบ ตรวจสมการได้ตรงตามโจทย์ และแยกส่วน transfer กับ self-bias ให้ทดสอบทีละส่วนง่าย

## AI Review
(เติมหลังคุยกับ AI ใน Step 2 — ต้องมีอย่างน้อย 2 ข้อ)

### ข้อเสนอ/คำถามจาก AI
1. ...
2. ...

### สิ่งที่ฉันตัดสินใจ (รับ/ไม่รับ และเพราะอะไร)
1. ...
2. ...
