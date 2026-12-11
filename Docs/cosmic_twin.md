# 🪐 Your Solar Twin — เอกสารอธิบายการทำงาน

> ผู้รับผิดชอบ: สมาชิกคนที่ 1 · คำสั่ง: `cosmic-twin` · ไฟล์หลัก: [`features/cosmic_twin.py`](../features/cosmic_twin.py), [`api/nasa_neows.py`](../api/nasa_neows.py)

## ฟีเจอร์นี้ทำอะไร

Your Solar Twin เป็น Quiz 6 ข้อที่ค้นหาว่าบุคลิกของผู้ใช้ใกล้เคียงกับดาวใดในระบบสุริยะ ผลลัพธ์มี 9 แบบ:

`Mercury`, `Venus`, `Earth`, `Mars`, `Jupiter`, `Saturn`, `Uranus`, `Neptune`, และ `Pluto`

จุดพิเศษคือคำถามไม่ใช่ข้อความตายตัว โปรแกรมจะใช้ **NASA Near Earth Object Web Service (NeoWs)** ดึงข้อมูล asteroid ที่เข้าใกล้โลกในวันนั้น แล้วนำชื่อ asteroid, ระยะใกล้สุด, ขนาด, สถานะ potentially hazardous และจำนวนรายการ มาสร้างสถานการณ์ของคำถามทั้ง 6 ข้อ

## วิธีใช้งาน

### รันในเครื่อง

```bash
python3 -m pip install -r requirements.txt
cp .env.example .env
# ใส่ NASA_API_KEY ลงใน .env
python3 main.py cosmic-twin
```

### รันผ่าน Docker

```bash
docker compose build
docker compose run --rm app cosmic-twin
```

พิมพ์ `1` ถึง `6` เพื่อเลือกคำตอบ หรือพิมพ์ `q` เพื่อออกจาก Quiz

## NASA API ที่ใช้

| รายการ | ค่า |
| --- | --- |
| API | NASA Near Earth Object Web Service (NeoWs) |
| Endpoint | `https://api.nasa.gov/neo/rest/v1/feed` |
| Authentication | `NASA_API_KEY` จาก `.env` ส่งเป็น query parameter `api_key` |
| Request | `start_date`, `end_date`, `api_key` |
| ข้อมูลที่ใช้ | ชื่อวัตถุ, วันเข้าใกล้, ระยะใกล้สุด, ขนาดโดยประมาณ, สถานะ potentially hazardous |

ตัวอย่าง request ที่โปรแกรมสร้าง:

```text
GET https://api.nasa.gov/neo/rest/v1/feed?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&api_key=NASA_API_KEY
```

## Flow การทำงาน

```mermaid
flowchart TD
    A["python3 main.py cosmic-twin"] --> B["main.py เรียก run_cosmic_twin()"]
    B --> C["อ่าน NASA_API_KEY จาก .env"]
    C --> D["เรียก NASA NeoWs 1 ครั้ง"]
    D --> E{"ได้ข้อมูล asteroid หรือไม่?"}
    E -- ได้ --> F["สร้างคำถาม 6 ข้อจากข้อมูลสด"]
    E -- ไม่ได้ / ไม่มี key --> G["ใช้ FALLBACK_OBJECTS พร้อมข้อความเตือน"]
    F --> H["ผู้ใช้ตอบ 1–6 ทุกข้อ"]
    G --> H
    H --> I["calculate_scores(): รวมคะแนนบุคลิก"]
    I --> J["determine_solar_twin(): เลือกผลลัพธ์"]
    J --> K["แสดงดาวคู่ใจ คำอธิบาย และคะแนน"]
```

## การสร้างคำถาม dynamic

หลัง API คืนรายการ Near-Earth Objects โปรแกรมเลือกข้อมูลสำคัญดังนี้:

| ข้อมูลที่เลือก | ใช้ในคำถาม |
| --- | --- |
| asteroid ที่ใกล้โลกที่สุด | ระยะใกล้สุด, วันเข้าใกล้, สถานการณ์หัวหน้าทีม |
| asteroid ที่มีขนาดใหญ่ที่สุด | คำถามเรื่องการมองข้อมูล/การสำรวจ |
| asteroid ที่ถูกจัดว่า potentially hazardous | คำถามเรื่องการสื่อสารความเสี่ยง |
| จำนวน asteroid ทั้งหมดในวันนั้น | คำถามเรื่องการจัดการข้อมูล |

ดังนั้นเมื่อข้อมูล NeoWs ในแต่ละวันเปลี่ยน เนื้อหาสถานการณ์ในทั้ง 6 ข้อจะเปลี่ยนตามด้วย

## ระบบคะแนนและผลลัพธ์

แต่ละคำตอบ 1–6 ให้คะแนนบุคลิกหลักหนึ่งแบบ:

| ตัวเลือก | บุคลิกหลัก | ผลลัพธ์หลัก |
| --- | --- | --- |
| 1 | รวดเร็ว ช่างวิเคราะห์ | Mercury |
| 2 | อ่อนโยน สื่อสารเก่ง | Venus |
| 3 | เอาใจใส่ น่าไว้ใจ | Earth |
| 4 | กล้าลงมือทำ | Mars |
| 5 | มองภาพใหญ่ | Jupiter |
| 6 | มีวินัย วางแผนดี | Saturn |

ผลลัพธ์พิเศษเกิดจากบุคลิกผสมที่มีคะแนนอย่างน้อย 2 คะแนนต่อด้าน:

| บุคลิกผสม | ผลลัพธ์ |
| --- | --- |
| Mercury + Mars | Uranus |
| Venus + Earth | Neptune |
| Mars + Saturn | Pluto |

หากคะแนนสูงสุดเท่ากัน โปรแกรมจะใช้ลำดับที่ประกาศใน `PLANETS` เพื่อให้ผลลัพธ์เดิมทุกครั้งสำหรับคำตอบชุดเดิม

## กรณีไม่มี API key หรือ API ใช้งานไม่ได้

Quiz จะไม่หยุดทำงาน โปรแกรมจะใช้ข้อมูลตัวอย่าง `FALLBACK_OBJECTS` และแสดงข้อความเตือนว่าไม่ใช่ข้อมูลสด สาเหตุที่อาจเกิดขึ้น:

- ไม่มีไฟล์ `.env` หรือ `NASA_API_KEY` ว่าง
- ไม่มีอินเทอร์เน็ต
- NASA NeoWs timeout หรือ API ตอบ error
- NASA NeoWs ไม่มีข้อมูลที่แสดงผลได้ในวันนั้น

## การทดสอบ

```bash
pytest -q tests/test_cosmic_twin.py
```

Test ครอบคลุม:

- คำถาม 6 ข้อ และ 6 ตัวเลือกต่อข้อ
- ข้อมูล asteroid ถูกนำมาใส่ในข้อความคำถาม
- ผลลัพธ์ทั้ง 9 ดาวสามารถเกิดขึ้นได้
- การกรอกตัวเลือกผิดและการออกด้วย `q`
- การเรียก NeoWs เพียงครั้งเดียวต่อการเริ่ม Quiz
