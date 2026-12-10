# 🌌 Your Birth Year — เอกสารอธิบายการทำงาน

> ผู้รับผิดชอบ: สมาชิกคนที่ 2 · คำสั่ง: `birth-year` (รอ Integration กับ Main CLI) · ไฟล์หลัก: [`features/birth_year.py`](../features/birth_year.py), [`api/nasa_api.py`](../api/nasa_api.py)

## สารบัญ

1. [ฟีเจอร์นี้ทำอะไร](#1-ฟีเจอร์นี้ทำอะไร)
2. [วิธีใช้งาน](#2-วิธีใช้งาน)
3. [ภาพรวมการทำงาน (Flowchart)](#3-ภาพรวมการทำงาน-flowchart)
4. [อธิบายทีละขั้นตอน](#4-อธิบายทีละขั้นตอน)
5. [API ที่ใช้: NASA APOD](#5-api-ที่ใช้-nasa-apod)
6. [สรุปฟังก์ชันทั้งหมด](#6-สรุปฟังก์ชันทั้งหมด)
7. [การทดสอบ](#7-การทดสอบ)
8. [คำถามที่พบบ่อยและข้อจำกัด](#8-คำถามที่พบบ่อยและข้อจำกัด)

---

## 1. ฟีเจอร์นี้ทำอะไร

ฟีเจอร์ **Your Birth Year** ให้ผู้ใช้กรอกวันเกิด แล้วโปรแกรมจะค้นหาภาพดาราศาสตร์ประจำวันนั้นจาก NASA Astronomy Picture of the Day (APOD)

แนวคิดคือ

**"ในวันที่คุณเกิด NASA มีภาพดาราศาสตร์อะไรเผยแพร่ให้คนทั่วโลกได้ชม?"**

เมื่อกรอกวันเกิด โปรแกรมจะดึงข้อมูล APOD ของวันนั้นมาแสดง ได้แก่

- **ชื่อภาพ (Title)** — ชื่อของภาพดาราศาสตร์
- **วันที่เผยแพร่ (Date)** — วันที่ของ APOD
- **คำอธิบาย (Explanation)** — รายละเอียดทางดาราศาสตร์เกี่ยวกับภาพ
- **บทความ APOD (Article URL)** — ลิงก์ไปยังหน้าบทความของ NASA
- **URL ภาพ (Image URL)** — ลิงก์ไปยังไฟล์ภาพโดยตรง กรณีเป็นภาพ
- **URL วิดีโอ (Video URL)** — ลิงก์วิดีโอ กรณี APOD ของวันนั้นเป็นวิดีโอและสามารถดึง URL ได้

ข้อมูลดึงจาก NASA APOD API ทุกครั้งที่ผู้ใช้เรียกใช้งาน จึงเป็นข้อมูลจากแหล่งข้อมูลจริง ไม่ได้เก็บภาพของทุกวันไว้ในโปรแกรม

### ไฟล์ที่เกี่ยวข้อง

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`features/birth_year.py`](../features/birth_year.py) | รับวันเกิด ตรวจสอบวันที่ เรียกข้อมูล APOD และแสดงผล CLI |
| [`api/nasa_api.py`](../api/nasa_api.py) | ติดต่อ NASA API ตรวจสอบ response และแปลงข้อมูลให้อยู่ในรูปแบบที่โปรแกรมใช้ |
| [`tests/test_birth_year.py`](../tests/test_birth_year.py) | Unit Tests ของฟีเจอร์ Birth Year |
| [`tests/test_nasa_api.py`](../tests/test_nasa_api.py) | Unit Tests ของ NASA API |
| [`main.py`](../main.py) | เมนูหลักที่ Leader จะเชื่อมต่อกับฟีเจอร์นี้ |

### Library ที่ใช้

| Library | หน้าที่ |
| --- | --- |
| `requests` | ส่ง HTTP request ไปยัง NASA API |
| `datetime` | แปลงและตรวจสอบวันเกิด |
| `html.parser` | ช่วยอ่าน HTML เพื่อดึง URL ของวิดีโอจาก HTML content |
| `pytest` | ใช้รันทดสอบโปรแกรม |

นอกเหนือจาก `requests` และ `pytest` แล้ว ส่วนอื่นใช้ Python standard library

---

## 2. วิธีใช้งาน

### 2.1 รันฟีเจอร์โดยตรง

ปัจจุบันสามารถทดสอบฟีเจอร์ได้โดยเรียก `run_birth_year()` โดยตรงจากโฟลเดอร์หลักของโปรเจกต์

```powershell
cd C:\working\cn330\g01

.\.venv\Scripts\python.exe -c "from features.birth_year import run_birth_year; run_birth_year()"
```

หากติดตั้ง dependencies แล้ว สามารถใช้คำสั่งนี้ได้เช่นกัน

```powershell
python -c "from features.birth_year import run_birth_year; run_birth_year()"
```

### 2.2 รันผ่าน Docker

ต้องติดตั้งและเปิดใช้งาน Docker Desktop (หรือ Docker Engine ที่รองรับ Docker Compose) ก่อน แล้วรันคำสั่งจากโฟลเดอร์หลักของโปรเจกต์:

```powershell
docker compose build
docker compose run --rm app birth-year
```

คำสั่งแรกใช้ build image ส่วนคำสั่งที่สองเริ่มฟีเจอร์ Birth Year ใน container และเปิดรับ input จาก Terminal ให้กรอกวันเกิดตาม prompt ที่แสดง

ใช้ `docker compose run` แทน `docker compose up` เพราะฟีเจอร์ต้องรับ input แบบโต้ตอบจากคีย์บอร์ด หากมีไฟล์ `.env` ค่าในไฟล์จะถูกส่งเข้า container ตามการตั้งค่าใน `compose.yml`; อย่า commit ไฟล์ `.env` ลง Git

### 2.3 วิธีกรอกวันเกิด

โปรแกรมรองรับวันเกิด 2 รูปแบบ

| รูปแบบ | ตัวอย่าง |
| --- | --- |
| YYYY-MM-DD | `2000-01-02` |
| DD/MM/YYYY | `02/01/2000` |

รองรับปี พ.ศ. ด้วย โดยถ้าปีที่กรอกตั้งแต่ 2400 ขึ้นไป โปรแกรมจะลบ 543 เพื่อแปลงเป็น ค.ศ. อัตโนมัติ

ตัวอย่าง

```text
02/01/2543
```

จะถูกแปลงเป็น

```text
2000-01-02
```

พิมพ์ `q` เพื่อออกจากฟีเจอร์

### 2.4 ตัวอย่างผลลัพธ์จริงจากการทดสอบ CLI

ตัวอย่างนี้แสดงโครงสร้างและชื่อส่วนที่ CLI ใช้จริง ค่าภายในวงเล็บเหลี่ยมเป็น placeholder สำหรับข้อมูลจาก API

```text
========================================================================
YOUR BIRTHDAY IN SPACE
  Image title         : [ชื่อภาพจาก NASA]
  Publication date    : [YYYY-MM-DD]
========================================================================

ASTRONOMY IMAGE
  Direct image URL    : [URL ภาพโดยตรง หรือ No direct image available.]

------------------------------------------------------------------------
THE STORY BEHIND THE IMAGE
  [คำอธิบายฉบับเต็มจาก NASA แสดงเป็นข้อความอ่านง่าย]

------------------------------------------------------------------------
REFERENCES & LINKS
  [ลิงก์จากคำอธิบาย เรียงตามลำดับ หรือ No references or links in the explanation.]

------------------------------------------------------------------------
IMAGE INFORMATION
  Image title         : [ชื่อภาพจาก NASA]
  Publication date    : [YYYY-MM-DD]
  Media type          : [image หรือ video]

------------------------------------------------------------------------
IMAGE RESOURCES
  NASA APOD article   : [URL บทความ]
  Direct image URL    : [URL ภาพโดยตรง หรือ No direct image available.]
  Video URL           : [แสดงเมื่อมี URL วิดีโอ]

------------------------------------------------------------------------
SOURCE
  NASA Astronomy Picture of the Day (APOD)
```

คำอธิบายจะแสดงครบโดยลบ HTML markup และจัดย่อหน้าให้อ่านง่าย ข้อความลิงก์ยังอยู่ในคำอธิบาย ส่วน URL ปลายทางจะแสดงแยกใน `REFERENCES & LINKS` ตามลำดับที่พบ

### วิธีอ่านผลลัพธ์

- **ชื่อภาพ** คือชื่อผลงาน APOD ที่ NASA เผยแพร่ในวันนั้น
- **วันที่เผยแพร่** ต้องตรงกับวันเกิดที่ผู้ใช้กรอก
- **คำอธิบาย** ให้ข้อมูลเกี่ยวกับวัตถุหรือปรากฏการณ์ทางดาราศาสตร์ในภาพ
- **บทความ APOD** ใช้เปิดหน้าเว็บบทความของ NASA
- **URL ภาพ** ใช้เปิดไฟล์ภาพโดยตรง ไม่ใช่ URL ของบทความ

ข้อควรจำ: URL บทความและ URL ภาพเป็นคนละอย่างกัน ห้ามนำ URL บทความมาแสดงแทน URL ภาพ

---

## 3. ภาพรวมการทำงาน (Flowchart)

```mermaid
flowchart TD
    A["ผู้ใช้เรียก run_birth_year()"] --> B["run(): รับวันเกิดจากผู้ใช้"]
    B --> C{"พิมพ์ q เพื่อออก?"}
    C -- ใช่ --> X["จบการทำงาน"]
    C -- ไม่ใช่ --> D["parse_birthday(): ตรวจสอบวันเกิด"]
    D --> E{"วันที่ถูกต้องไหม?"}
    E -- ไม่ถูกต้อง --> F["แสดงข้อความเตือน"] --> B
    E -- ถูกต้อง --> G["show_birth_apod(): แสดงข้อมูล APOD"]
    G --> H["get_birth_apod(): ตรวจวันเกิดก่อนเรียก API"]
    H --> I{"วันที่ตั้งแต่ 1995-06-16 หรือไม่?"}
    I -- ไม่ใช่ --> J["แจ้งว่าไม่มีข้อมูล APOD"] --> X
    I -- ใช่ --> K["get_apod(): ส่ง Request ไป NASA"]
    K --> L[("NASA APOD API")]
    L --> M{"เรียก API สำเร็จไหม?"}
    M -- ไม่สำเร็จ --> N["จัดการ NoDataError / NasaApiError"] --> X
    M -- สำเร็จ --> O["ตรวจสอบและ Normalize JSON"]
    O --> P["แยก Article URL / Image URL / Video URL"]
    P --> Q["แสดงข้อมูล Birth Year บน CLI"]
    Q --> X
```

สรุปเป็นภาษาคนใน 1 บรรทัด

**รับวันเกิด → ตรวจสอบรูปแบบวันที่ → ตรวจว่ามีข้อมูล APOD หรือไม่ → เรียก NASA API → ตรวจสอบข้อมูล → แสดงภาพดาราศาสตร์ประจำวันเกิด**

---

## 4. อธิบายทีละขั้นตอน

### ขั้นที่ 1 — เริ่มต้นฟีเจอร์: `run_birth_year()`

ฟังก์ชันนี้เป็น Entry Point สำหรับให้ Main CLI เรียกใช้งาน

```python
def run_birth_year() -> None:
    """Entry point สำหรับให้ CLI หลักเรียกใช้ฟีเจอร์ Birth Year."""
    run()
```

หน้าที่คือส่งต่อไปยัง `run()` ซึ่งควบคุมการรับ input และการทำงานทั้งหมด

เหตุผลที่แยกชื่อ `run_birth_year()` ออกมา คือเพื่อให้ Main CLI สามารถเรียกใช้ฟีเจอร์ได้ตาม Interface ที่กำหนดไว้ใน README

### ขั้นที่ 2 — รับวันเกิด: `run()`

ฟังก์ชันนี้วนถามวันเกิดจนกว่าผู้ใช้จะกรอกวันที่ถูกต้องหรือพิมพ์ `q`

```python
while True:
    text = input(
        "กรอกวันเกิด (YYYY-MM-DD หรือ DD/MM/YYYY, q = ออก): "
    )

    if text.strip().lower() == "q":
        return

    try:
        birthday = parse_birthday(text)
    except ValueError as e:
        print(f"⚠️  {e}")
        continue

    show_birth_apod(birthday)
    return
```

การทำงาน

1. รับข้อความวันเกิดจากผู้ใช้
2. ถ้าพิมพ์ `q` ให้จบการทำงาน
3. ส่งข้อความไปตรวจสอบด้วย `parse_birthday()`
4. ถ้าวันที่ผิด ให้แสดง Error แล้วกลับไปถามใหม่
5. ถ้าวันที่ถูกต้อง ให้เรียก `show_birth_apod()`

### ขั้นที่ 3 — ตรวจสอบวันเกิด: `parse_birthday(text)`

ฟังก์ชันนี้แปลงข้อความที่ผู้ใช้กรอกให้เป็น Python `date` object

รองรับ 2 รูปแบบ

```python
"%Y-%m-%d"
"%d/%m/%Y"
```

ลำดับการทำงาน

1. ตัดช่องว่างด้านหน้าและด้านหลัง
2. ทดลองแปลงวันที่ด้วยรูปแบบที่รองรับ
3. หากปีตั้งแต่ 2400 ขึ้นไป ให้ถือว่าเป็นปี พ.ศ. และลบ 543
4. ตรวจสอบว่าเป็นวันที่จริงหรือไม่
5. ตรวจสอบว่าวันเกิดไม่อยู่ในอนาคต
6. คืนค่าเป็น `date`

ตัวอย่าง

| Input | ผลลัพธ์ |
| --- | --- |
| `2000-01-02` | `date(2000, 1, 2)` |
| `02/01/2000` | `date(2000, 1, 2)` |
| `02/01/2543` | `date(2000, 1, 2)` |
| `abc` | `ValueError` |
| `2023-02-30` | `ValueError` |
| วันที่ในอนาคต | `ValueError` |

ข้อควรระวัง: Python จะตรวจสอบวันที่ในปฏิทินให้อัตโนมัติ เช่น วันที่ 30 กุมภาพันธ์จะไม่สามารถสร้างเป็น `date` object ได้

### ขั้นที่ 4 — ตรวจสอบช่วงวันที่ APOD: `get_birth_apod(birthday)`

NASA APOD เริ่มมีข้อมูลตั้งแต่วันที่ **16 มิถุนายน 1995**

ดังนั้นฟังก์ชันนี้จะตรวจสอบก่อนเรียก API

```python
APOD_START = datetime.strptime(
    APOD_START_DATE, "%Y-%m-%d"
).date()
```

หากวันเกิดก่อนวันที่ 16 มิถุนายน 1995 จะยก `BeforeApodError`

```python
if birthday < APOD_START:
    raise BeforeApodError(
        "ไม่มีข้อมูลภาพสำหรับวันเกิดนี้ "
        "NASA APOD เริ่มมีข้อมูลตั้งแต่วันที่ 16 มิถุนายน 1995"
    )
```

ถ้าวันเกิดอยู่ในช่วงที่มีข้อมูล จะเรียก

```python
return get_apod(birthday.isoformat())
```

การแยกขั้นตอนนี้ทำให้ไม่ต้องเสียเวลาเรียก API ในกรณีที่ไม่มีข้อมูลอยู่แล้ว

### ขั้นที่ 5 — เรียก NASA API: `get_apod(date_str)`

ฟังก์ชันนี้อยู่ใน `api/nasa_api.py`

หน้าที่หลักคือ

1. ตรวจสอบรูปแบบวันที่
2. ตรวจสอบว่าไม่เก่ากว่าวันเริ่มต้นของ APOD
3. แปลงวันที่เป็นรูปแบบที่ Endpoint ต้องการ
4. ส่ง HTTP GET Request ไปยัง NASA
5. ตรวจสอบ HTTP Status Code
6. อ่าน JSON response
7. เลือกข้อมูลของวันที่ร้องขอ
8. ตรวจสอบ field ที่จำเป็น
9. คืนข้อมูลในรูปแบบ Dictionary

ตัวอย่างการแปลงวันที่

```python
date_str = "2000-01-02"

requested_date = datetime.strptime(
    date_str, "%Y-%m-%d"
).date()

date_code = requested_date.strftime("%y%m%d")
```

ผลลัพธ์

```text
2000-01-02 → 000102
```

### ขั้นที่ 6 — แปลงข้อมูลจาก API

NASA API อาจตอบกลับมาเป็น JSON Object หรือ JSON List

โปรแกรมจึงต้องตรวจสอบชนิดข้อมูลและเลือกข้อมูลที่ตรงกับวันที่ต้องการ

ข้อมูลที่ Normalize แล้วจะมี field หลักดังนี้

| Field | ความหมาย |
| --- | --- |
| `date` | วันที่เผยแพร่ |
| `title` | ชื่อภาพ |
| `explanation` | คำอธิบาย |
| `media_type` | ประเภทสื่อ เช่น `image` หรือ `video` |
| `url` | URL ของบทความ APOD |
| `hdurl` | URL ภาพโดยตรง (ถ้ามี) |
| `video_url` | URL วิดีโอโดยตรง (ถ้าดึงได้) |

ตัวอย่างข้อมูลที่โปรแกรมนำไปใช้

```python
{
    "date": "2000-01-02",
    "title": "The Largest Rock Known",
    "explanation": "...",
    "media_type": "image",
    "url": "https://science.nasa.gov/...",
    "hdurl": "https://assets.science.nasa.gov/...",
    "video_url": None,
}
```

> ตัวอย่างนี้แสดงโครงสร้างข้อมูลสำหรับอธิบายการทำงาน ไม่ใช่การรับประกันว่าทุกวันที่ API จะมี field ทุกตัวครบถ้วน

### ขั้นที่ 7 — แสดงผลบน CLI: `show_birth_apod(birthday)`

ฟังก์ชันนี้รับวันเกิดและเรียก `get_birth_apod()` เพื่อดึงข้อมูล

หากเกิดข้อผิดพลาด จะจัดการแยกเป็น 2 กลุ่ม

```python
try:
    apod = get_birth_apod(birthday)

except NoDataError as e:
    print(f"⚠️  {e}")
    return False

except NasaApiError as e:
    print(f"❌ {e}")
    return False
```

หากสำเร็จ จะพิมพ์ข้อมูลบน Terminal ตามโครงสร้างนี้

```text
YOUR BIRTHDAY IN SPACE
  Image title         : [ชื่อภาพ]
  Publication date    : [วันที่เผยแพร่]

ASTRONOMY IMAGE
  Direct image URL    : [URL ภาพโดยตรง หรือ No direct image available.]

THE STORY BEHIND THE IMAGE
  [คำอธิบายภาษาอังกฤษฉบับเต็ม แปลงจาก HTML และจัดย่อหน้าให้อ่านง่าย]

REFERENCES & LINKS
  1. [ข้อความลิงก์] — [URL ปลายทาง]

IMAGE INFORMATION
  Image title         : [ชื่อภาพ]
  Publication date    : [วันที่เผยแพร่]
  Media type          : [ชนิดสื่อ]

IMAGE RESOURCES
  NASA APOD article   : [URL บทความ]
  Direct image URL    : [URL ภาพโดยตรง หรือ No direct image available.]
  Video URL           : [แสดงเมื่อมี URL วิดีโอ]

SOURCE
  NASA Astronomy Picture of the Day (APOD)
```

จากนั้นแสดง URL ตามประเภทสื่อ

**กรณีเป็นภาพ**

```text
Direct image URL : [hdurl เมื่อมี URL ภาพโดยตรง]
```

**กรณีเป็นวิดีโอ**

```text
No direct image available.
Video URL : [video_url เมื่อมี URL วิดีโอ]
```

วิดีโอจะไม่แสดง `hdurl` เป็น URL ภาพ และ URL บทความจะแสดงแยกจาก URL สื่อใน `IMAGE RESOURCES` คำอธิบาย NASA จะแสดงเป็นข้อความธรรมดาโดยคงเนื้อหาและย่อหน้าไว้ ส่วน URL ของ hyperlink จะถูกรวบรวมใน `REFERENCES & LINKS` โดยคงข้อความ anchor ลำดับเดิม และรายการซ้ำ

---

## 5. API ที่ใช้: NASA APOD

APOD ย่อมาจาก Astronomy Picture of the Day เป็นบริการของ NASA ที่เผยแพร่ภาพหรือสื่อทางดาราศาสตร์พร้อมคำอธิบายประกอบในแต่ละวัน

| หัวข้อ | รายละเอียด |
| --- | --- |
| ผู้ให้บริการ | NASA |
| ชื่อบริการ | Astronomy Picture of the Day (APOD) |
| Endpoint ที่ใช้งาน | `https://science.nasa.gov/wp-json/wp/v2/apod-basic` |
| รูปแบบวันที่ใน Path | `YYMMDD` |
| HTTP Method | GET |
| Response | JSON |
| วันเริ่มต้นข้อมูล | 1995-06-16 |
| Timeout | 10 วินาที ตามค่าที่กำหนดใน API module |

### 5.1 ส่งอะไรไปยัง API

ตัวอย่างวันเกิด

```text
2000-01-02
```

โปรแกรมแปลงเป็น

```text
000102
```

แล้วนำไปใช้กับ Endpoint โดยส่ง HTTP GET Request

### 5.2 API ส่งอะไรกลับมา

ข้อมูลที่ API ส่งกลับมาเป็น JSON ซึ่งอาจมีข้อมูลของ APOD ในรูปแบบ Object หรือ List

โปรแกรมจะตรวจสอบข้อมูลที่ได้รับและเลือก Record ที่ตรงกับวันที่ร้องขอ

ตัวอย่างข้อมูลที่นำมาแสดง

```json
{
  "date": "2000-01-02",
  "title": "The Largest Rock Known",
  "explanation": "There, that faint dot in the center...",
  "media_type": "image",
  "url": "https://science.nasa.gov/image-article/...",
  "hdurl": "https://assets.science.nasa.gov/..."
}
```

### 5.3 ความแตกต่างของ URL

สิ่งสำคัญคือ URL แต่ละตัวมีหน้าที่ต่างกัน

| Field | ใช้ทำอะไร |
| --- | --- |
| `url` | เปิดหน้า APOD Article |
| `hdurl` | เปิดไฟล์ภาพโดยตรง |
| `video_url` | เปิดวิดีโอโดยตรง หากสามารถดึงได้ |

ตัวอย่าง

```text
Article URL:
https://science.nasa.gov/image-article/apod-2000-january-02-the-largest-rock-known/

Image URL:
https://assets.science.nasa.gov/dynamicimage/...
```

ดังนั้นจึงไม่ควรใช้ `url` แทน `hdurl` เพราะจะทำให้ผู้ใช้กด URL ภาพแล้วกลับไปยังหน้าบทความแทน

### 5.4 การจัดการข้อผิดพลาด

| สถานการณ์ | วิธีจัดการ |
| --- | --- |
| วันที่ไม่ถูกต้อง | `ValueError` |
| วันเกิดอยู่ในอนาคต | `ValueError` |
| วันเกิดก่อน 1995-06-16 | `BeforeApodError` |
| API ไม่พบข้อมูล | `NoDataError` |
| HTTP Error | `NasaApiError` |
| HTTP 429 | แจ้งปัญหาการเรียก API มากเกินไป |
| Timeout / Network Error | แจ้งปัญหาการเชื่อมต่อ |
| JSON ไม่ถูกต้อง | แจ้งข้อผิดพลาดของ API |
| Response ไม่มี field จำเป็น | แจ้งข้อผิดพลาดของข้อมูล |

### 5.5 ทำไมต้องแยก API กับ Feature

โปรแกรมแบ่งหน้าที่ออกเป็น 2 ส่วน

- `api/nasa_api.py` รับผิดชอบการติดต่อ NASA และจัดรูปแบบข้อมูล
- `features/birth_year.py` รับผิดชอบการรับวันเกิด ตรวจสอบวันที่ และแสดงผลให้ผู้ใช้

ข้อดีคือ หากในอนาคตเปลี่ยน API หรือ Endpoint จะสามารถแก้ส่วน API โดยไม่จำเป็นต้องเปลี่ยนวิธีรับวันเกิดหรือรูปแบบการแสดงผลทั้งหมด

---

## 6. สรุปฟังก์ชันทั้งหมด

### `features/birth_year.py`

| ฟังก์ชัน / คลาส | รับ | คืน | หน้าที่ |
| --- | --- | --- | --- |
| `run_birth_year()` | ไม่มี | `None` | Entry Point สำหรับ Main CLI |
| `run()` | ไม่มี | `None` | วนรับวันเกิดและควบคุม Flow |
| `parse_birthday(text)` | ข้อความวันเกิด | `date` | แปลงและตรวจสอบวันเกิด |
| `get_birth_apod(birthday)` | `date` | `dict` | ตรวจช่วงวันที่และเรียก NASA API |
| `show_birth_apod(birthday)` | `date` | `bool` | แสดงข้อมูล APOD และจัดการ Error |
| `BeforeApodError` | ข้อความ Error | Exception | แจ้งกรณีวันเกิดก่อนวันเริ่มต้น APOD |

### `api/nasa_api.py`

| ฟังก์ชัน / คลาส | รับ | คืน | หน้าที่ |
| --- | --- | --- | --- |
| `get_apod(date_str)` | วันที่รูปแบบ `YYYY-MM-DD` | `dict` | เรียก NASA API และคืนข้อมูล APOD ที่ Normalize แล้ว |
| `_VideoUrlParser` | HTML tags | — | ช่วยค้นหา URL ของวิดีโอจาก HTML |
| `_extract_video_url(basic_html)` | HTML string | `str` หรือ `None` | ดึง URL วิดีโอจาก HTML content |
| `NasaApiError` | ข้อความ Error | Exception | Error ทั่วไปจาก NASA API |
| `NoDataError` | ข้อความ Error | Exception | Error กรณีไม่มีข้อมูล APOD |

> ฟังก์ชันที่ขึ้นต้นด้วย `_` เป็น Helper ภายใน ไม่ได้ตั้งใจให้ Feature อื่นเรียกใช้โดยตรง

### หลักการออกแบบ

- แยกการติดต่อ API ออกจากการแสดงผล CLI
- ตรวจสอบวันเกิดก่อนส่ง Request
- ใช้ Exception แยกประเภทข้อผิดพลาด
- Normalize ข้อมูลจาก API ก่อนส่งให้ Feature
- แยก Article URL ออกจาก Direct Media URL
- ออกแบบ `run_birth_year()` ให้ Main CLI เรียกใช้งานได้

---

## 7. การทดสอบ

ใช้ `pytest` สำหรับทดสอบฟังก์ชันต่าง ๆ โดย Unit Tests จะจำลองการตอบกลับของ API เพื่อไม่ต้องเรียก NASA จริงทุกครั้งที่รัน Test

### คำสั่งทดสอบ

ทดสอบเฉพาะ NASA API

```powershell
python -m pytest tests/test_nasa_api.py -q
```

ทดสอบเฉพาะ Birth Year

```powershell
python -m pytest tests/test_birth_year.py -q
```

ทดสอบทั้งหมด

```powershell
python -m pytest -q
```

### ผลการทดสอบล่าสุด

```text
....................... [100%]

23 passed in 0.27s
```

**ผลล่าสุด: 23 Tests Passed**

### สิ่งที่ทดสอบ

| ไฟล์ / กลุ่ม Test | สิ่งที่ทดสอบ |
| --- | --- |
| `test_nasa_api.py` | การเรียก API และส่งวันที่ |
| `test_nasa_api.py` | การแปลงและตรวจสอบ JSON response |
| `test_nasa_api.py` | การเลือกข้อมูลวันที่ตรงกับที่ร้องขอ |
| `test_nasa_api.py` | การจัดการ HTTP Error และ API Error |
| `test_birth_year.py` | การแสดงชื่อ วันที่ คำอธิบาย และ URL |
| `test_birth_year.py` | การแยก URL ภาพและวิดีโอ |
| `test_birth_year.py` | การจัดการ `NoDataError` และ `NasaApiError` |
| `test_birth_year.py` | การกรอกวันที่ผิดและการออกจากโปรแกรม |
| `test_birth_year.py` | การเรียก `run_birth_year()` |

> Unit Tests ไม่จำเป็นต้องเชื่อมต่ออินเทอร์เน็ตจริง เพราะใช้ Mock สำหรับจำลองข้อมูลและข้อผิดพลาดจาก API ส่วนการทดสอบ CLI จริงเป็นการทดสอบแยกต่างหาก

### ทดสอบด้วยมือ (Manual Testing)

รันคำสั่ง

```powershell
.\.venv\Scripts\python.exe -c "from features.birth_year import run_birth_year; run_birth_year()"
```

จากนั้นทดลองกรอกข้อมูลตามตาราง

| สิ่งที่ทดสอบ | Input | ผลที่คาดหวัง |
| --- | --- | --- |
| วันเกิดปกติ | `2000-01-02` | แสดงข้อมูล APOD |
| รูปแบบวัน/เดือน/ปี | `02/01/2000` | แสดงข้อมูล APOD |
| ปี พ.ศ. | `02/01/2543` | แปลงเป็นปี 2000 |
| วันเกิดในอนาคต | วันที่ในอนาคต | แสดง Error |
| วันเกิดก่อน APOD เริ่ม | `01/01/1990` | แจ้งว่าไม่มีข้อมูล |
| รูปแบบผิด | `abc` | แสดง Error และถามใหม่ |
| ออกจากโปรแกรม | `q` | จบการทำงาน |

---

## 8. คำถามที่พบบ่อยและข้อจำกัด

**ทำไมบางวันถึงไม่มีข้อมูล?**

NASA APOD เริ่มมีข้อมูลตั้งแต่วันที่ 16 มิถุนายน 1995 หากวันเกิดก่อนหน้านั้น โปรแกรมจะไม่เรียก API และแจ้งว่าไม่มีข้อมูลสำหรับวันเกิดดังกล่าว

**ทำไม URL บทความกับ URL ภาพถึงไม่เหมือนกัน?**

เพราะ `url` เป็นลิงก์ไปยังหน้า APOD Article ส่วน `hdurl` เป็นลิงก์ไปยังไฟล์ภาพโดยตรง ทั้งสองมีหน้าที่แตกต่างกัน

**ถ้าวันนั้นเป็นวิดีโอจะเกิดอะไรขึ้น?**

โปรแกรมจะตรวจ `media_type` หากเป็น `video` จะแสดง `video_url` แยกต่างหาก และไม่แสดง `hdurl` เป็น URL ภาพ ส่วน URL บทความยังแสดงใน `IMAGE RESOURCES`

**ทำไมบางรายการไม่มี URL ภาพโดยตรง?**

เพราะ API อาจไม่มี `hdurl` สำหรับข้อมูลบางรายการ โปรแกรมจึงแสดงข้อความว่าไม่มี URL ภาพโดยตรง แทนการนำ URL บทความมาใช้แทน

**ทำไมคำอธิบายมี HTML tags?**

ข้อมูล `explanation` จาก NASA อาจมี HTML markup เช่น `<strong>` และ `<a>` ปะปนอยู่ CLI จะแสดงข้อความโดยไม่แสดง tags หรือ attributes; URL ของลิงก์จะถูกรวบรวมไว้ในส่วน `REFERENCES & LINKS`

**ต้องเชื่อมอินเทอร์เน็ตหรือไม่?**

ต้องเชื่อมอินเทอร์เน็ตเมื่อใช้งานจริง เพราะโปรแกรมต้องส่ง Request ไปยัง NASA API เพื่อดึงข้อมูล APOD ของวันเกิด

**Unit Test ต้องใช้อินเทอร์เน็ตไหม?**

ไม่จำเป็น เพราะ Unit Tests ใช้ Mock จำลองการตอบกลับจาก API แต่ Manual Test ที่เรียก NASA จริงต้องใช้อินเทอร์เน็ต

**ทำไมต้องมี `run_birth_year()` ทั้งที่มี `run()` อยู่แล้ว?**

`run()` เป็นฟังก์ชันควบคุมการทำงานภายใน Feature ส่วน `run_birth_year()` เป็น Entry Point ที่ตั้งชื่อให้ตรงกับ Interface ที่ Main CLI ใช้เรียกฟีเจอร์ ทำให้แต่ละ Feature มีรูปแบบการเรียกที่สม่ำเสมอ

**ฟีเจอร์นี้เชื่อมกับ Main CLI แล้วหรือยัง?**

ตัว Feature มี Entry Point `run_birth_year()` พร้อมใช้งานแล้ว แต่การเชื่อมต่อกับ `main.py` เป็นขั้นตอน Integration ที่ Leader รับผิดชอบ

เมื่อเชื่อมเสร็จแล้ว ผู้ใช้จึงจะสามารถเรียกฟีเจอร์ผ่านคำสั่ง `birth-year` ได้ตามที่กำหนดใน Main CLI

---

**สรุปการทำงาน**

Your Birth Year เป็นฟีเจอร์ที่รับวันเกิดจากผู้ใช้ แล้วค้นหาข้อมูล Astronomy Picture of the Day จาก NASA ในวันเดียวกัน โดยแบ่งการทำงานเป็นส่วนรับและตรวจสอบวันเกิด ส่วนเรียก API และส่วนแสดงผล CLI

การแยกแต่ละส่วนทำให้โค้ดดูแลรักษาง่าย ทดสอบได้โดยไม่ต้องเชื่อมต่อ API จริงทุกครั้ง และสามารถนำไปเชื่อมต่อกับ Main CLI ของโปรเจกต์ COSMIC YOU ได้