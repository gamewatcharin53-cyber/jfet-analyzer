# Lab 05 — JFET Analyzer Design

## Problem Statement
ผมต้องการเครื่องมือสำหรับคำนวณและตรวจคำตอบ DC ของ N-channel JFET สองส่วนคือ Transfer Characteristic และ Self-bias Q-point การที่ผมคำนวณมือมีหลายขั้น เสี่ยงผิดพลาดเรื่องหน่วย ช่วงการทำงานของโมเดล และการเลือกรากคำตอบ โปรแกรมนี้จะรับพารามิเตอร์วงจร แล้วแสดงตาราง/กราฟ/ค่า Q-point พร้อมหน่วยและสถานะความถูกต้องของโมเดล เพื่อให้ผู้ใช้เทียบกับการคำนวณมือได้อย่างตรวจสอบย้อนกลับได้

## Scope
- หัวข้อ: N-channel JFET (DC) เท่านั้น
- แบบจำลอง: Shockley equation สำหรับ transfer characteristic และสมการ DC self-bias
- รูปแบบโปรแกรม: Python script รันผ่าน CLI (`python main.py`) + กราฟด้วย `matplotlib`
- วิธีใช้งาน (แบบ A): ปรับค่าเริ่มต้นใน `main.py` แล้วรันครั้งเดียว ได้ตารางใน terminal และไฟล์กราฟ `outputs/transfer_curve.png`

## Input / Output Contract

### หน่วยที่ใช้ทั้งระบบ
ใช้ชุดหน่วยเดียวกันทั้งโปรแกรม: `mA` สำหรับกระแส, `kΩ` สำหรับความต้านทาน, `V` สำหรับแรงดัน
(การคูณ `mA × kΩ` ให้ค่าเป็น `V` ได้โดยตรง ไม่ต้องแปลงเป็น SI ภายในถ้าคำนวณด้วยชุดนี้ให้สอดคล้องกันทุกสมการ)

### Inputs
| ชื่อ | ความหมาย | หน่วย | ขอบเขต/เงื่อนไข |
|---|---|---:|---|
| `IDSS` | Drain current ที่ `VGS=0` | mA | ต้อง `> 0` |
| `VP` | Pinch-off voltage (`VGS(off)`) | V | ต้อง `< 0` (N-channel) |
| `VGS` | Gate-source voltage (จุดคำนวณ transfer) | V | ช่วงโมเดล `VP <= VGS <= 0`; `VGS < VP` = cutoff; `VGS > 0` = invalid/out of scope |
| `VDD` | แรงดันจ่าย drain (self-bias) | V | ต้อง `> 0` |
| `RD` | Drain resistor | kΩ | ต้อง `>= 0` |
| `RS` | Source resistor (self-bias) | kΩ | ต้อง `> 0` |

### Outputs
| Output | รายละเอียด |
|---|---|
| Transfer table | ตาราง `VGS (V)` และ `ID (mA)` สำหรับช่วง `VP` ถึง `0` (step 0.5 V) |
| Transfer curve | กราฟ `ID (mA)` vs `VGS (V)` บันทึกที่ `outputs/transfer_curve.png` |
| Self-bias result | `IDQ (mA)`, `VGSQ (V)`, `VDS (V)`, `status` |
| Status/Error | `valid` / `cutoff` / `invalid input` / `warning: model not applicable` พร้อมข้อความชัดเจน |

### กรณีที่ให้คำตอบไม่ได้/ไม่น่าเชื่อถือ
- พารามิเตอร์นอกขอบเขต (เช่น `VP>=0`, `IDSS<=0`, `RS<=0`) → แสดง error และไม่คำนวณต่อ
- `VGS > 0` → นอกขอบเขต Lab 5 (ไม่ใช้สมการ Shockley ต่อ)
- Self-bias ได้รากนอกช่วงฟิสิกส์ → invalid/no physical root
- คำนวณได้แต่ `VDS < VGS - VP` → warning: model not applicable (ไม่รายงานว่าเป็น Q-point ที่เชื่อถือได้)

## Functional Requirements
- **FR-01 Transfer calculation:** โปรแกรมรับ `IDSS`, `VP` และช่วง `VGS` แล้วคำนวณ `ID` ด้วย `ID = IDSS * (1 - VGS/VP)^2` เฉพาะช่วง `VP <= VGS <= 0`; กรณี `VGS < VP` ให้คืนค่า cutoff (`ID=0`) และกรณี input นอกขอบเขตให้แจ้ง error
- **FR-02 Transfer output:** โปรแกรมแสดงตารางค่า `VGS, ID` ใน terminal และสร้างกราฟ `ID (mA)` vs `VGS (V)` พร้อมชื่อแกนและหน่วย แล้วบันทึกเป็น `outputs/transfer_curve.png`
- **FR-03 Self-bias Q-point:** โปรแกรมรับ `VDD, RD, RS, IDSS, VP` แล้วแก้จุดทำงานจาก `VGS = -ID*RS` ร่วมกับสมการ Shockley โดยเลือกเฉพาะรากที่อยู่ในช่วงฟิสิกส์ `VP <= VGS <= 0` จากนั้นคำนวณ `VDS = VDD - ID*(RD+RS)` และแสดง `IDQ, VGSQ, VDS, status`
- **FR-04 Model validity check:** โปรแกรมตรวจเงื่อนไข `VDS >= VGS - VP` สำหรับ self-bias; ถ้าไม่ผ่านให้แสดง warning ว่าโมเดลไม่ครอบคลุม และไม่รายงานผลเป็น Q-point ที่เชื่อถือได้

## Non-functional Requirements
- **NFR-01 Units clarity:** ทุกค่าที่รับและแสดงผลต้องระบุหน่วยชัดเจน (`mA, kΩ, V`) และใช้ชุดหน่วยสอดคล้องกันทั้งระบบ
- **NFR-02 Reproducibility & clarity:** รันด้วยคำสั่งที่ระบุใน README ได้ซ้ำบนเครื่องที่มี Python + matplotlib; โค้ดแยกฟังก์ชันตามหน้าที่ (transfer/model/solver) และข้อความ error/warning อ่านเข้าใจได้

## Acceptance Criteria
| ID | Input / เงื่อนไข | Expected behavior |
|---|---|---|
| AC-01 | `IDSS=8 mA, VP=-4 V, VGS=0 V` | ได้ `ID = 8 mA` |
| AC-02 | `IDSS=8 mA, VP=-4 V, VGS=-4 V` | ได้ `ID = 0 mA` (cutoff boundary) |
| AC-03 | `IDSS=8 mA, VP=-4 V, VGS=-2 V` | ได้ `ID = 2 mA` (จาก Shockley) |
| AC-04 | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | ได้ Q-point ทางฟิสิกส์ (`VP <= VGS <= 0`) และแสดง `IDQ,VGSQ,VDS,status` พร้อมหน่วย; ผ่านเงื่อนไข saturation |
| AC-05 | เปลี่ยนจาก AC-04 เป็น `VDD=6 V` (ค่าอื่นเดิม) | โปรแกรมตรวจเงื่อนไขโมเดลแล้วแสดง warning/model not applicable หาก `VDS < VGS - VP` (ไม่แสดงเป็นผลสำเร็จหลอก) |
| AC-06 | `VP=0 V` หรือ `VGS=+1 V` หรือ `IDSS<=0` | โปรแกรมแจ้ง invalid input/model limit และไม่คำนวณผลที่ไม่น่าเชื่อถือ |

## Out-of-Scope
- AC/small-signal analysis, gain, frequency response
- MOSFET, BJT, multi-stage amplifier
- เว็บแอป/GUI, Flask, ngspice, Playwright automation
- การใช้ค่าจริงจาก datasheet ทุกยี่ห้อ/อุณหภูมิ/พารามิเตอร์ non-ideal

## Architecture / Data Flow (Step 4)

### Data Flow Diagram

```mermaid
flowchart TD
    A[User sets input values in main.py<br/>IDSS, VP, VGS range, VDD, RD, RS<br/>unit: mA, kΩ, V] --> B[Validate inputs]
    B -->|invalid| X[Show error message<br/>stop calculation]
    B -->|valid| C[Transfer Model<br/>jfet_model.py]
    B -->|valid| D[Self-Bias Solver<br/>self_bias.py]

    C --> C1[Loop VGS from VP to 0 step 0.5V]
    C1 --> C2[ID = IDSS*(1-VGS/VP)^2<br/>cutoff if VGS < VP]
    C2 --> E[Transfer table + plot<br/>ID mA vs VGS V]

    D --> D1[Solve ID with VGS = -ID*RS<br/>pick physical root: VP <= VGS <= 0]
    D1 --> D2[Compute VDS = VDD - ID*(RD+RS)]
    D2 --> D3{VDS >= VGS - VP ?}
    D3 -->|yes| F[Q-point result + status valid]
    D3 -->|no| G[WARNING: model not applicable]

    E --> H[Terminal output + outputs/transfer_curve.png]
    F --> H
    G --> H
```

### Module Responsibilities
| Module | หน้าที่ | Input | Output |
|---|---|---|---|
| `main.py` | กำหนดค่าเริ่มต้น เรียกคำนวณ และแสดง/บันทึกผล | ค่าคงที่ของผู้ใช้ | ตาราง terminal, ไฟล์กราฟ PNG, สรุป Q-point |
| `src/jfet_model.py` | ตรวจพารามิเตอร์ JFET และคำนวณ transfer curve | `IDSS, VP, VGS` หรือช่วง `VGS` | `ID` ต่อจุด, list จุดสำหรับตาราง/กราฟ, error/cutoff status |
| `src/self_bias.py` | คำนวณ self-bias Q-point และตรวจช่วงโมเดล | `VDD, RD, RS, IDSS, VP` | `IDQ, VGSQ, VDS, status` (valid/warning/invalid) |

### Design Review
Design reviewed and approved by me.
เหตุผล: โครงสร้างแยกส่วน transfer กับ self-bias ชัดเจน ทำให้ทดสอบทีละส่วนได้ ตรวจหน่วยและช่วงโมเดลได้ก่อนคำนวณ และผลลัพธ์มีทั้งตาราง กราฟ และสถานะ warning ตรงกับโจทย์ Lab 5 โดยไม่เกินขอบเขต 3 ชั่วโมง
