# COSMIC YOU

COSMIC YOU คือโปรแกรม Python แบบ command-line ที่ชวนผู้ใช้สำรวจจักรวาลในมุมสนุก ๆ ผ่าน 4 ฟีเจอร์ ได้แก่ แบบทดสอบ Cosmic Twin, ภาพดาราศาสตร์ในวันเกิดจาก NASA, การวิเคราะห์ Cosmic Compatibility และอายุบนดาวเคราะห์ต่าง ๆ

โปรเจกต์นี้ใช้ **NASA Astronomy Picture of the Day (APOD) API** สำหรับฟีเจอร์ Birth Year โดยฟีเจอร์อื่นเป็นการคำนวณหรือแบบทดสอบเพื่อความบันเทิง

> สถานะ: อยู่ระหว่างพัฒนา — คำสั่งและฟีเจอร์ด้านล่างคือ interface ที่ทีมตกลงจะพัฒนา

## ฟีเจอร์

| คำสั่ง | ฟีเจอร์ | ผู้รับผิดชอบ |
| --- | --- | --- |
| `help` | แสดงคำสั่งและวิธีใช้งาน | คนที่ 1 |
| `list` | แสดงรายการฟีเจอร์และชนิดข้อมูล | คนที่ 1 |
| `cosmic-twin` | Quiz 6 คำถามแบบ dynamic จาก NASA NeoWs เพื่อค้นหาดาวคู่ใจ 9 ดวง: Mercury ถึง Pluto | คนที่ 1 |
| `birth-year` | ค้นหาภาพ Astronomy Picture of the Day ตามวันเกิด | คนที่ 2 |
| `compatibility` | คำนวณความเข้ากันได้ของคนสองคนเพื่อความบันเทิง | คนที่ 3 |
| `cosmic-age` | เปรียบเทียบอายุของคุณบนดาวเคราะห์ทั้ง 8 ดวง | คนที่ 4 |

## โครงสร้างโปรเจกต์

```text
CN330_DekThaijapaiNASA/
├── main.py                    # CLI หลักและการเรียกแต่ละฟีเจอร์
├── features/
│   ├── cosmic_twin.py         # Quiz Cosmic Twin
│   ├── birth_year.py          # Birth Year
│   ├── compatibility.py       # Cosmic Compatibility
│   └── cosmic_age.py          # Cosmic Age
├── api/
│   └── nasa_api.py            # ตัวเรียก NASA APOD API
├── utils/
│   └── validators.py          # ตัวช่วยตรวจสอบ input (ผู้ดูแลจะตกลงร่วมกัน)
├── requirements.txt
├── Dockerfile
├── compose.yml
└── .env                       # เก็บ API key เฉพาะในเครื่อง — ห้าม commit
```

## เริ่มต้นใช้งาน

ต้องติดตั้ง Python 3.10 ขึ้นไปและ Git ก่อน

```bash
git clone https://github.com/panifield/CN330_DekThaijapaiNASA.git
cd CN330_DekThaijapaiNASA
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

บน Windows ให้เปิด virtual environment ด้วย:

```powershell
.venv\Scripts\Activate.ps1
```

## NASA APOD API

ฟีเจอร์ `birth-year` ใช้ NASA APOD Basic API ผ่าน HTTP GET โดยระบุวันที่ใน path รูปแบบ `YYMMDD`:

```text
https://science.nasa.gov/wp-json/wp/v2/apod-basic/{YYMMDD}
```

API key เป็น optional สำหรับ implementation ปัจจุบัน หากต้องการกำหนด key ให้ใส่ `NASA_API_KEY` ในไฟล์ `.env` ที่ root:

```dotenv
NASA_API_KEY=ใส่_API_key_ของคุณที่นี่
```

หากไม่กำหนดหรือเว้นค่าว่าง ระบบจะส่ง request โดยไม่มี API key 

### ข้อควรระวัง

- เก็บไฟล์ .env ไว้เฉพาะในเครื่องของตนเอง

- ห้าม commit หรือ push ไฟล์ .env ขึ้น Git

- ตรวจสอบว่า .env ถูกเพิ่มไว้ใน .gitignore แล้ว


## วิธีใช้

เมื่อพัฒนาเสร็จ ให้เรียกโปรแกรมด้วยรูปแบบนี้:

```bash
python main.py help
python main.py list
python main.py cosmic-twin
python main.py birth-year
python main.py compatibility
python main.py cosmic-age
```

`cosmic-twin` ใช้ `NASA_API_KEY` เพื่อเรียก NASA NeoWs แล้วสร้างคำถามทั้ง 6 ข้อจากข้อมูล asteroid ที่เข้าใกล้โลกในวันนั้น เช่น ชื่อ ขนาด ระยะใกล้สุด และสถานะความเสี่ยง หากไม่มี key หรือ API ใช้งานไม่ได้ จะใช้ข้อมูลตัวอย่างที่โปรแกรมระบุชัดเจนเพื่อให้ Quiz ยังเล่นได้

## ใช้งานด้วย Docker

หลังจากเพิ่ม `Dockerfile` และ `compose.yml` แล้ว ให้รัน:

```bash
docker compose up --build
```

## ข้อตกลงการพัฒนา

- `main` คือ branch ที่พร้อมใช้งานเสมอ
- ทุกคนพัฒนางานใน branch ของตัวเองและเปิด Pull Request ก่อน merge เข้า `main`
- ห้ามแก้ `main.py` พร้อมกันโดยไม่แจ้ง Leader
- แต่ละไฟล์ฟีเจอร์จะ export ฟังก์ชัน entry point ดังนี้ เพื่อให้ `main.py` เรียกใช้ได้ตรงกัน:

```python
# features/cosmic_twin.py
def run_cosmic_twin() -> None: ...

# features/birth_year.py
def run_birth_year() -> None: ...

# features/compatibility.py
def run_compatibility() -> None: ...

# features/cosmic_age.py
def run_cosmic_age() -> None: ...
```

## ทีมงาน

ดูรายละเอียดการแบ่งงานและ checklist ได้ที่ [flow_task.md](flow_task.md)
