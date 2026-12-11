# COSMIC YOU — Timeline งานและ Checklist ทีม

> หลักการ: ทำงานใน branch ของตนเอง, commit งานเป็นระยะ, ทดสอบก่อนเปิด Pull Request (PR) และ **ห้ามใส่ NASA API Key ลง GitHub**

## Phase 0 — ตกลงงานและเตรียม Repository (วันแรก)

- [x] **คนที่ 1 — Leader:** สร้าง/ตรวจ GitHub repository แล้ว — repository คือ `panifield/CN330_DekThaijapaiNASA` *(การเพิ่มสมาชิกต้องทำผ่านสิทธิ์ GitHub ของเจ้าของ repository)*
- [x] **คนที่ 1 — Leader:** สร้าง branch ที่ requirement กำหนด: `main` และ `list`
- [x] **คนที่ 1 — Leader:** สร้าง branch ฟีเจอร์: `feature/cosmic-twin`, `feature/birth-year`, `feature/compatibility`, `feature/cosmic-age`
- [x] **คนที่ 1 — Leader:** สร้างโครงสร้างโฟลเดอร์ `features/`, `api/`, `utils/` พร้อมไฟล์ `__init__.py`
- [x] **คนที่ 1 — Leader:** บันทึกข้อตกลง interface ใน README: ฟีเจอร์ทุกตัวต้อง export `run_<feature>() -> None` เพื่อให้ `main.py` เรียกใช้ได้ตรงกัน
- [x] **ทุกคน:** clone repository, checkout branch ของตัวเอง และยืนยันว่า push/เปิด PR ได้ *(ต้องทำจากบัญชี GitHub ของสมาชิกแต่ละคน)*
  ```bash
  git clone https://github.com/panifield/CN330_DekThaijapaiNASA.git
  cd CN330_DekThaijapaiNASA
  git switch <branch-ของตัวเอง>
  git push -u origin <branch-ของตัวเอง>
  ```
- [x] **ทุกคน:** ตกลงชื่อคำสั่ง CLI ที่จะใช้: `help`, `list`, `cosmic-twin`, `birth-year`, `compatibility`, `cosmic-age`

**เสร็จ Phase นี้ก่อน:** ทุกคนเริ่มเขียนโค้ดใน branch ตัวเองได้

## Phase 1 — วางระบบขั้นต่ำที่ทุกงานพึ่งพา (วัน 1–2)

- [x] **คนที่ 1 — Leader:** สร้าง `main.py` แบบเริ่มต้น และวาง CLI/เมนูหลัก
- [x] **คนที่ 1 — Leader:** ทำคำสั่ง `help` เพื่อแสดงคำสั่งและวิธีใช้
- [x] **คนที่ 1 — Leader:** ทำคำสั่ง `list` เพื่อแสดงประเภทข้อมูล/ฟีเจอร์ที่แอปรองรับ
- [x] **คนที่ 1 — Leader:** เปิด PR ของงาน `list` จาก branch `list`
- [x] **คนที่ 4:** สร้าง `.gitignore` เพื่อกัน `venv/`, `.env`, `__pycache__/` และไฟล์ลับไม่ให้ขึ้น Git
- [x] **คนที่ 4:** สร้าง `requirements.txt` เวอร์ชันเริ่มต้น
- [x] **คนที่ 2:** สมัคร/ขอ NASA API Key และบันทึกไว้เฉพาะใน `.env` ภายในเครื่อง
- [x] **คนที่ 2:** ทดลองเรียก NASA APOD API และสรุป endpoint/ตัวแปรแวดล้อมที่ต้องใช้ให้ Leader
- [x] **คนที่ 3:** ออกแบบสูตรคะแนนและเกณฑ์ผลลัพธ์ Compatibility
- [x] **คนที่ 4:** รวบรวมค่า orbital period ของดาวเคราะห์ทั้ง 8 ดวง พร้อมแหล่งอ้างอิงสำหรับการคำนวณ

**เสร็จ Phase นี้ก่อน:** Leader มี CLI เริ่มต้น, ทีมรู้รูปแบบการเชื่อมฟีเจอร์, และ NASA API ใช้งานได้

## Phase 2 — พัฒนาฟีเจอร์แยกกัน (วัน 2–4, ทำพร้อมกันได้)

### คนที่ 1 — Cosmic Twin

- [x] สร้าง `features/cosmic_twin.py`
- [x] เขียนคำถาม Quiz 5–8 ข้อ พร้อมตัวเลือก
- [x] สร้างระบบเก็บ/รวมคะแนน
- [x] กำหนดผลลัพธ์ 9 แบบ: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto
- [x] แสดงผลพร้อมคำอธิบายที่อ่านง่าย
- [x] ทดสอบอย่างน้อย 4 ชุดคำตอบให้ได้ผลลัพธ์ครบทุกประเภท
- [x] เปิด PR: `feature/cosmic-twin` → `main`

### คนที่ 2 — Birth Year และ NASA API

- [x] สร้าง `api/nasa_api.py` เรียก NASA APOD Basic API ด้วย HTTP GET และ Single Date Endpoint (`YYMMDD`)
- [x] รองรับ `NASA_API_KEY` แบบ optional จาก environment หรือ `.env` โดยไม่ฝังคีย์ใน source code
- [x] สร้าง `features/birth_year.py` พร้อม entry point `run_birth_year() -> None`
- [x] รับและตรวจสอบวันเกิดรูปแบบ `YYYY-MM-DD` และ `DD/MM/YYYY` รวมปี พ.ศ., วันอนาคต และวันที่ไม่ถูกต้อง
- [x] ดึงและแสดง title, APOD date, คำอธิบายที่แปลง HTML เป็นข้อความธรรมดา และ article URL
- [x] แยก direct image URL (`hdurl`) และ video URL ตาม `media_type`
- [x] จัดการวันที่ไม่มีข้อมูล, timeout, connection error และ API error โดยไม่ทำให้ CLI crash
- [x] เพิ่ม unit tests แบบ mock สำหรับ NASA API และ Birth Year โดยไม่เรียก network จริง
- [x] เพิ่ม `api/apod_request.py` สำหรับทดลองเรียก Single Date Endpoint โดยไม่ใช้ API key
- [x] อธิบาย endpoint และการตั้งค่า API key แบบ optional ใน README
- [x] เปิด PR: `feature/birth-year` → `main`

### คนที่ 3 — Cosmic Compatibility

- [x] สร้าง `features/compatibility.py`
- [x] รับและตรวจสอบวันเกิดของผู้ใช้ 2 คน
- [x] คำนวณ Compatibility score
- [x] แสดงผลตามเกณฑ์: Cosmic Soulmates / Perfect Orbit / Distant Stars / Different Galaxies
- [x] เพิ่มข้อความอธิบายหรือชื่อคู่ดาว
- [x] ทดสอบวันเกิดหลายกรณี รวมถึง input ผิด
- [x] สร้าง `AUTHORS` และเลือก/เพิ่ม `LICENSE`
- [x] เปิด PR: `feature/compatibility` → `main`

### คนที่ 4 — Cosmic Age และ Docker

- [x] สร้าง `features/cosmic_age.py`
- [x] รับและตรวจสอบวันเกิด (รวมถึงวันในอนาคต)
- [x] คำนวณอายุเป็นวันบนโลก
- [x] แปลงเป็นอายุของดาวเคราะห์ทั้ง 8 ดวง
- [x] แสดงผลลัพธ์เป็นตารางที่อ่านง่าย
- [x] สร้าง `Dockerfile`
- [x] สร้าง `compose.yml`
- [x] ทดสอบรันแอปใน Docker
- [x] เปิด PR: `feature/cosmic-age` → `main`

## Phase 3 — รวมระบบและทดสอบ (วัน 4–5)

- [x] **สมาชิกแต่ละคน:** ตรวจโค้ดตัวเอง, resolve comment ใน PR และแจ้ง Leader เมื่อพร้อม merge
- [x] **คนที่ 1 — Leader:** review/merge PR ของทุกฟีเจอร์ทีละอันเข้า `main`
- [x] **คนที่ 1 — Leader:** เชื่อม `cosmic-twin`, `birth-year`, `compatibility`, `cosmic-age` เข้ากับ `main.py`
- [x] **คนที่ 1 — Leader:** แก้ import path, command name และ merge conflict ที่เกิดจากการรวมงาน
- [x] **ทุกคน:** ทดสอบคำสั่ง `help` และ `list`
- [x] **ทุกคน:** ทดสอบทั้ง 4 ฟีเจอร์ด้วย input ปกติและ input ผิด
- [x] **คนที่ 2:** ทดสอบ error ของ NASA API/ไม่มี API key
- [x] **คนที่ 4:** ทดสอบ `docker compose build` + `docker compose run --rm app <คำสั่ง>` และแจ้งปัญหา dependency ให้ทีม
- [x] **คนที่ 1 — Leader:** ยืนยันว่าโปรแกรมรันจาก CLI และจาก Docker ได้ก่อน freeze โค้ด

## Phase 4 — เอกสารและส่งงาน (วันสุดท้าย)

- [x] **คนที่ 1:** เขียน README ส่วน Overview, โครงสร้างโปรเจกต์, วิธีติดตั้ง และตัวอย่างการใช้ทุกคำสั่ง
- [x] **คนที่ 2:** เติม README ส่วน NASA APOD Basic API, API key แบบ optional และการตั้งค่า `NASA_API_KEY` ใน `.env`
- [x] **คนที่ 3:** ตรวจ `AUTHORS` ให้มีสมาชิกครบ และตรวจ `LICENSE`
- [x] **คนที่ 4:** ตรวจ `requirements.txt`, `.gitignore`, `.gitattributes`, `Dockerfile`, `compose.yml`
- [x] **ทุกคน:** ตรวจว่า repository ไม่มี `venv/`, `.env`, API key หรือไฟล์ขยะ *(ลบ `features/__pycache__/__init__.cpython-315.pyc` ที่เคยถูก track แล้ว; ต้อง commit deletion นี้)*
- [ ] **ทุกคน:** ตรวจ README ตั้งแต่ clone → install → run ได้จริงตามคำสั่งที่เขียน *(รอ rebuild Docker image และทดสอบใน clone ใหม่)*
- [ ] **คนที่ 1 — Leader:** ตรวจ deliverables รอบสุดท้ายและ merge ทุกอย่างเข้า `main`
- [ ] **ทุกคน:** เตรียม presentation 5–10 นาที: API ที่เลือก, ฟีเจอร์, และ contribution ของแต่ละคน

## เกณฑ์พร้อมส่ง

- [ ] `main` เป็นเวอร์ชันที่รันได้และผ่านการทดสอบ
- [ ] มี branch `list` และ branch ฟีเจอร์ของสมาชิกตาม requirement
- [ ] CLI มี `help`, `list` และครบ 4 ฟีเจอร์
- [ ] รันได้ทั้งในเครื่องและผ่าน Docker
- [ ] README, AUTHORS, LICENSE, requirements, Docker และไฟล์ Git configuration ครบ
