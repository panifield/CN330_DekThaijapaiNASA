# COSMIC YOU

COSMIC YOU คือโปรแกรม Python แบบ command-line สำหรับสำรวจจักรวาลในมุมสนุก ๆ ผ่านข้อมูลจริงจาก NASA ผู้ใช้สามารถทำแบบทดสอบ Solar Twin, ดูภาพดาราศาสตร์ในวันเกิด, ดู Cosmic Compatibility ของสองคน และเปรียบเทียบอายุบนดาวเคราะห์ต่าง ๆ


## ฟีเจอร์

| คำสั่ง | ความสามารถ | ข้อมูล NASA ที่ใช้ |
| --- | --- | --- |
| `help` | แสดงคู่มือการใช้ CLI และ Docker | - |
| `list` | แสดงรายการฟีเจอร์ | - |
| `cosmic-twin` | Quiz 6 คำถามแบบ dynamic เพื่อหาดาวคู่ใจ 9 ดวง รวม Pluto | NASA NeoWs |
| `birth-year` | ค้นหา Astronomy Picture of the Day ตามวันเกิด | NASA APOD Basic |
| `compatibility` | วิเคราะห์ความเข้ากันได้จากวันเกิด 2 คน | NASA JPL Horizons |
| `cosmic-age` | คำนวณอายุบนดาวเคราะห์ 8 ดวง | NASA JPL Horizons |

เอกสารอธิบายรายละเอียดของฟีเจอร์:

- [Cosmic Twin](Docs/cosmic_twin.md)
- [Birth Year](Docs/birthyear.md)
- [Cosmic Compatibility](Docs/compatibility.md)
- [Cosmic Age](Docs/cosmic_age.md)

## ความต้องการของระบบ

- Python 3.10 หรือใหม่กว่า (แนะนำ 3.12)
- Git
- Docker Desktop และ Docker Compose (กรณีต้องการรันผ่าน Docker)
- อินเทอร์เน็ต สำหรับข้อมูล NASA แบบสด

## เริ่มต้นใช้งานบนเครื่อง

```bash
git clone https://github.com/panifield/CN330_DekThaijapaiNASA.git
cd CN330_DekThaijapaiNASA
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

## ตั้งค่า NASA API Key

Cosmic Twin ใช้ NASA NeoWs เพื่อดึงข้อมูล asteroid แล้วสร้างคำถามทั้ง 6 ข้อแบบ dynamic จึงควรตั้ง `NASA_API_KEY` ในไฟล์ `.env`:

```bash
cp .env.example .env
```

แก้ไฟล์ `.env`:

```dotenv
NASA_API_KEY=your_nasa_api_key_here
```

ห้าม commit `.env` หรือ API key ขึ้น GitHub เด็ดขาด

หากไม่มี key หรือเชื่อมต่อ API ไม่ได้ Cosmic Twin จะระบุชัดเจนว่าใช้ข้อมูลตัวอย่างและยังเล่น Quiz ได้ ส่วน JPL Horizons และ NASA Image Library เป็น public API ที่ไม่ต้องใช้ key

## วิธีใช้ CLI

ดูคู่มือทั้งหมดจากโปรแกรม:

```bash
python3 main.py help
```

คำสั่งทั้งหมด:

```bash
python3 main.py list
python3 main.py cosmic-twin
python3 main.py birth-year
python3 main.py compatibility
python3 main.py cosmic-age
```

| ฟีเจอร์ | Input |
| --- | --- |
| Cosmic Twin | เลือก `1–6` ในแต่ละข้อ หรือพิมพ์ `q` เพื่อออก |
| Birth Year | วันเกิดรูปแบบ `YYYY-MM-DD` หรือ `DD/MM/YYYY` |
| Compatibility | วันเกิดของผู้ใช้ 2 คน รูปแบบ `DD/MM/YYYY` |
| Cosmic Age | วันเกิดรูปแบบ `YYYY-MM-DD` หรือ `q` เพื่อออก |

## ใช้งานด้วย Docker

Docker ติดตั้ง Python dependencies ให้ใน container จึงไม่จำเป็นต้องสร้าง virtual environment ในเครื่อง

```bash
docker compose build
```

โปรเจกต์เป็น interactive CLI ให้ใช้ `docker compose run --rm` เพื่อพิมพ์ input จากคีย์บอร์ด:

```bash
docker compose run --rm app help
docker compose run --rm app list
docker compose run --rm app cosmic-twin
docker compose run --rm app birth-year
docker compose run --rm app compatibility
docker compose run --rm app cosmic-age
```

- `run` สร้าง container เพื่อรันคำสั่งเดียว
- `--rm` ลบ container ชั่วคราวหลังโปรแกรมจบ
- ไม่แนะนำ `docker compose up` สำหรับฟีเจอร์ interactive

ก่อนส่งงาน แนะนำทดสอบ image ใหม่ทั้งหมด:

```bash
docker compose build --no-cache
docker compose run --rm app help
docker compose run --rm app cosmic-twin
```

## การทดสอบ

หลังติดตั้ง dependencies แล้วรัน automated tests:

```bash
pytest -q
```

หรือผ่าน Docker:

```bash
docker compose run --rm --entrypoint pytest app -q
```

## โครงสร้างโปรเจกต์

```text
CN330_DekThaijapaiNASA/
├── main.py                   # จุดเริ่มต้นของ CLI
├── features/
│   ├── cosmic_twin.py        # Solar Twin Quiz
│   ├── birth_year.py         # APOD ตามวันเกิด
│   ├── compatibility.py      # Compatibility ของผู้ใช้ 2 คน
│   └── cosmic_age.py         # อายุบนดาวเคราะห์
├── api/
│   ├── nasa_neows.py         # NASA NeoWs
│   ├── nasa_api.py           # NASA APOD Basic
│   ├── horizons_positions.py # JPL Horizons สำหรับ Compatibility
│   └── jpl_horizons.py       # JPL Horizons สำหรับ Cosmic Age
├── tests/                    # Automated tests
├── Docs/                     # เอกสารของแต่ละฟีเจอร์
├── Dockerfile
├── compose.yml
├── requirements.txt
├── AUTHORS
└── LICENSE
```

## ทีมงาน

รายชื่อสมาชิกอยู่ใน [AUTHORS](AUTHORS) 

## License

เผยแพร่ภายใต้ [MIT License](LICENSE)
