# COSMIC YOU

COSMIC YOU คือโปรแกรม Python แบบ command-line ที่ชวนผู้ใช้สำรวจจักรวาลในมุมสนุก ๆ ผ่าน 4 ฟีเจอร์ ได้แก่ แบบทดสอบ Cosmic Twin, ภาพดาราศาสตร์ในวันเกิดจาก NASA, การวิเคราะห์ Cosmic Compatibility และอายุบนดาวเคราะห์ต่าง ๆ

โปรเจกต์เชื่อมกับ NASA APIs เพื่อใช้ข้อมูลจริง ได้แก่ NASA NeoWs สำหรับ Cosmic Twin, APOD สำหรับ Birth Year และ JPL Horizons สำหรับ Compatibility/Cosmic Age โดยฟีเจอร์แนวบุคลิกและความสัมพันธ์จัดทำเพื่อความบันเทิงเท่านั้น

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
│   ├── nasa_neows.py          # NASA NeoWs: ข้อมูล asteroid สำหรับ Cosmic Twin
│   ├── nasa_api.py            # NASA APOD API สำหรับ Birth Year
│   ├── horizons_positions.py  # JPL Horizons: ตำแหน่งดาวสำหรับ Compatibility
│   └── jpl_horizons.py        # JPL Horizons: ข้อมูลดาวสำหรับ Cosmic Age
├── tests/                     # Automated tests ของแต่ละฟีเจอร์
├── requirements.txt
├── Dockerfile
├── compose.yml
└── .env                       # เก็บ API key เฉพาะในเครื่อง — ห้าม commit
```

## เริ่มต้นใช้งานบนเครื่อง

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

## ตั้งค่า NASA API Key

คัดลอกไฟล์ตัวอย่างเป็น `.env` ก่อน:

```bash
cp .env.example .env
```

จากนั้นใส่ key ของตนเอง:

```dotenv
NASA_API_KEY=ใส่_API_key_ของคุณที่นี่
```

`cosmic-twin` ใช้ key นี้กับ NASA NeoWs เพื่อดึงข้อมูล asteroid แบบสด แล้วสร้างคำถามทั้ง 6 ข้อจากชื่อ ขนาด ระยะใกล้สุด และสถานะความเสี่ยงของวัตถุในวันนั้น หากไม่มี key หรือ API ใช้งานไม่ได้ โปรแกรมจะใช้ข้อมูลตัวอย่างที่ระบุชัดเจน และ Quiz ยังเล่นได้

`birth-year` เรียก NASA APOD Basic API เพื่อค้นหาภาพตามวันเกิด ส่วน `compatibility` และ `cosmic-age` เรียก NASA JPL Horizons ซึ่งเป็น public API ที่ไม่ต้องใช้ key และมี fallback เมื่อ API ใช้งานไม่ได้

### ข้อควรระวัง

- เก็บไฟล์ .env ไว้เฉพาะในเครื่องของตนเอง

- ห้าม commit หรือ push ไฟล์ .env ขึ้น Git

- ตรวจสอบว่า .env ถูกเพิ่มไว้ใน .gitignore แล้ว


## คำสั่ง CLI บนเครื่อง

หลัง activate virtual environment แล้ว ใช้คำสั่งเหล่านี้:

```bash
python3 main.py help
python3 main.py list
python3 main.py cosmic-twin
python3 main.py birth-year
python3 main.py compatibility
python3 main.py cosmic-age
```

| คำสั่ง | สิ่งที่ทำ | ข้อมูลที่ต้องกรอก |
| --- | --- | --- |
| `help` | แสดงคู่มือคำสั่ง Python และ Docker | ไม่มี |
| `list` | แสดงฟีเจอร์ทั้งหมดของแอป | ไม่มี |
| `cosmic-twin` | ตอบ Quiz 6 ข้อเพื่อหาดาวคู่ใจ | เลือก `1–6` ต่อข้อ หรือ `q` เพื่อออก |
| `birth-year` | ดู APOD ตามวันเกิด | `YYYY-MM-DD` หรือ `DD/MM/YYYY` |
| `compatibility` | เปรียบเทียบวันเกิด 2 คน | `DD/MM/YYYY` สองครั้ง |
| `cosmic-age` | คำนวณอายุบนดาวทั้ง 8 ดวง | `YYYY-MM-DD` |

## ใช้งานด้วย Docker

Docker จะสร้าง Python environment และติดตั้ง dependencies ให้ ไม่ต้องสร้าง virtual environment เอง

```bash
docker compose build
```

โปรเจกต์เป็น interactive CLI จึงใช้ `docker compose run --rm` แทน `docker compose up` เพื่อส่ง input จากคีย์บอร์ดเข้าโปรแกรม:

```bash
docker compose run --rm app help
docker compose run --rm app list
docker compose run --rm app cosmic-twin
docker compose run --rm app birth-year
docker compose run --rm app compatibility
docker compose run --rm app cosmic-age
```

ความหมายของคำสั่ง:

- `docker compose build` สร้าง image ชื่อ `cosmic-you` และติดตั้ง package จาก `requirements.txt`
- `docker compose run app <command>` สร้าง container เพื่อรันคำสั่ง CLI หนึ่งครั้ง
- `--rm` ลบ container ชั่วคราวเมื่อโปรแกรมจบ จึงไม่เกิด container ค้างจำนวนมาก
- `stdin_open: true` และ `tty: true` ใน `compose.yml` ทำให้พิมพ์คำตอบ Quiz/วันเกิดได้

### ทดสอบเหมือนเครื่องใหม่ก่อนส่ง

รัน build โดยไม่ใช้ cache แล้วลองทุกคำสั่ง:

```bash
docker compose build --no-cache
docker compose run --rm app help
docker compose run --rm app list
docker compose run --rm app cosmic-twin
docker compose run --rm app birth-year
docker compose run --rm app compatibility
docker compose run --rm app cosmic-age
```

ถ้าจะทดสอบแบบเดียวกับอาจารย์ ให้ clone repository ใหม่ลงโฟลเดอร์อื่น แล้วรันคำสั่ง Docker ชุดเดียวกันจากโฟลเดอร์นั้น โดยสร้าง `.env` จาก `.env.example` ก่อนหากต้องการใช้ข้อมูล NeoWs แบบสด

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
