"""Your Solar Twin — แบบทดสอบค้นหาดาวคู่ใจของคุณในระบบสุริยะ."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol, Sequence

InputFunction = Callable[[str], str]
OutputFunction = Callable[[str], None]


class ImageSearchResult(Protocol):
    """ข้อมูลขั้นต่ำของภาพ NASA ที่ใช้แสดงท้าย Quiz."""

    title: str
    description: str
    preview_url: str | None
    page_url: str


ImageSearchFunction = Callable[[str], ImageSearchResult | None]


@dataclass(frozen=True)
class Planet:
    name: str
    thai_name: str
    emoji: str
    description: str
    strength: str


@dataclass(frozen=True)
class Choice:
    text: str
    archetype: str


@dataclass(frozen=True)
class Question:
    text: str
    choices: tuple[Choice, ...]


PLANETS: dict[str, Planet] = {
    "mercury": Planet("Mercury", "ดาวพุธ", "☿", "คุณคิดไว ปรับตัวเก่ง และมักจับโอกาสใหม่ได้ก่อนใคร", "พลังของคุณคือไหวพริบ การสื่อสาร และความคล่องตัว"),
    "venus": Planet("Venus", "ดาวศุกร์", "♀", "คุณให้ความสำคัญกับความสัมพันธ์ ความงาม และบรรยากาศที่ทุกคนสบายใจ", "พลังของคุณคือเสน่ห์ ความสร้างสรรค์ และการประสานผู้คน"),
    "earth": Planet("Earth", "โลก", "🌍", "คุณสมดุล อบอุ่น และเป็นพื้นที่ปลอดภัยที่คนรอบตัวพึ่งพาได้", "พลังของคุณคือความเอาใจใส่ ความมั่นคง และการดูแลผู้อื่น"),
    "mars": Planet("Mars", "ดาวอังคาร", "♂", "คุณกล้าตัดสินใจ รักความท้าทาย และพร้อมลงมือทำเมื่อเห็นเป้าหมาย", "พลังของคุณคือความกล้า แรงผลักดัน และความเด็ดขาด"),
    "jupiter": Planet("Jupiter", "ดาวพฤหัสบดี", "♃", "คุณมองภาพใหญ่ มองโลกในแง่ดี และอยากพาทุกคนไปถึงสิ่งที่ดีกว่า", "พลังของคุณคือวิสัยทัศน์ ความใจกว้าง และการสร้างแรงบันดาลใจ"),
    "saturn": Planet("Saturn", "ดาวเสาร์", "♄", "คุณรอบคอบ มีวินัย และค่อย ๆ สร้างความสำเร็จจากพื้นฐานที่แข็งแรง", "พลังของคุณคือความรับผิดชอบ ความอดทน และการวางแผน"),
    "uranus": Planet("Uranus", "ดาวยูเรนัส", "⛢", "คุณเป็นนักคิดนอกกรอบ รักอิสระ และกล้าท้าทายวิธีเดิม ๆ", "พลังของคุณคือความคิดใหม่ ความเป็นตัวเอง และการเปลี่ยนแปลง"),
    "neptune": Planet("Neptune", "ดาวเนปจูน", "♆", "คุณอ่อนไหว เข้าอกเข้าใจผู้อื่น และมีโลกจินตนาการที่ลึกซึ้ง", "พลังของคุณคือความเห็นอกเห็นใจ สัญชาตญาณ และความสร้างสรรค์"),
    "pluto": Planet("Pluto", "ดาวพลูโต", "♇", "คุณมีความมุ่งมั่นลึกซึ้งและเปลี่ยนความท้าทายให้กลายเป็นพลังได้", "พลังของคุณคือความเข้มแข็ง การฟื้นตัว และการเปลี่ยนแปลงตัวเอง"),
}

# ผู้ใช้เลือกได้ 6 บุคลิกต่อข้อ; ดาวชั้นนอกเกิดจากบุคลิก 2 ด้านที่เด่นพร้อมกัน
COMBINATION_PLANETS = {
    "uranus": ("mercury", "mars"),
    "neptune": ("venus", "earth"),
    "pluto": ("mars", "saturn"),
}


def _choices(*texts: str) -> tuple[Choice, ...]:
    """สร้างตัวเลือก 6 ข้อเรียงตาม Mercury ถึง Saturn."""
    keys = ("mercury", "venus", "earth", "mars", "jupiter", "saturn")
    return tuple(Choice(text, key) for text, key in zip(texts, keys, strict=True))


QUESTIONS: tuple[Question, ...] = (
    Question("เมื่อคุณมีเวลาว่างหนึ่งวัน คุณอยากใช้มันแบบไหน?", _choices(
        "ออกไปสำรวจร้านหรือสถานที่ใหม่ทันที", "ทำสิ่งสวยงามหรือใช้เวลาดี ๆ กับคนพิเศษ", "พักผ่อนและดูแลคนที่บ้าน", "ออกกำลังกายหรือรับความท้าทาย", "วางแผนทริปใหญ่หรือเรียนรู้เรื่องใหม่", "จัดระเบียบชีวิตและทำสิ่งที่ค้างไว้")),
    Question("เมื่อเจอปัญหาที่ยาก คุณมักเริ่มจากอะไร?", _choices(
        "รวบรวมข้อมูลแล้วหาทางเลือกที่เร็วที่สุด", "คุยกับทุกฝ่ายเพื่อให้บรรยากาศไม่ตึงเครียด", "ดูว่าปัญหานี้กระทบใครบ้างและช่วยกันแก้", "ตัดสินใจแล้วลงมือแก้ทันที", "มองภาพใหญ่และหาโอกาสที่ซ่อนอยู่", "แยกเป็นขั้นตอนและแก้ตามแผน")),
    Question("เพื่อนมักชมคุณเรื่องใดมากที่สุด?", _choices(
        "หัวไวและคุยสนุก", "มีรสนิยมและเข้ากับคนง่าย", "ใจดีและไว้ใจได้", "ใจสู้และไม่กลัวอะไร", "คิดบวกและให้คำแนะนำดี", "รับผิดชอบและทำงานละเอียด")),
    Question("ถ้าต้องเลือกบทบาทในทีม คุณอยากเป็นแบบไหน?", _choices(
        "คนประสานข้อมูลและแก้ปัญหาเฉพาะหน้า", "คนดูแลบรรยากาศและงานดีไซน์", "คนคอยสนับสนุนให้ทุกคนทำงานร่วมกัน", "คนลุยงานหนักและผลักดันทีม", "คนกำหนดวิสัยทัศน์และโอกาสใหม่", "คนวางระบบ กำหนดเวลา และตรวจความเรียบร้อย")),
    Question("คุณรู้สึกภูมิใจที่สุดเมื่อ...", _choices(
        "หาทางออกฉลาด ๆ ได้ก่อนคนอื่น", "ทำให้คนรอบตัวมีความสุข", "ช่วยให้คนอื่นรู้สึกปลอดภัย", "เอาชนะเป้าหมายที่ท้าทาย", "ทำให้คนอื่นมองเห็นความเป็นไปได้ใหม่", "ทำงานยากจนสำเร็จตามมาตรฐาน")),
    Question("คุณอยากให้คนจดจำคุณในแบบไหน?", _choices(
        "ช่างคิด ช่างคุย และทันทุกสถานการณ์", "อ่อนโยน มีเสน่ห์ และสร้างความสุข", "อบอุ่นและอยู่เคียงข้างเสมอ", "กล้าหาญและพร้อมนำหน้า", "ใจกว้างและพาทุกคนเติบโต", "มั่นคง มีวินัย และน่าเชื่อถือ")),
)


def calculate_scores(answers: Sequence[int]) -> dict[str, int]:
    """รวมคะแนนจากคำตอบ 1–6 และคำนวณคะแนนดาวจากบุคลิกผสม."""
    if len(answers) != len(QUESTIONS):
        raise ValueError(f"ต้องมีคำตอบทั้งหมด {len(QUESTIONS)} ข้อ")

    scores = {key: 0 for key in PLANETS}
    for number, (question, answer) in enumerate(zip(QUESTIONS, answers), start=1):
        if not 1 <= answer <= len(question.choices):
            raise ValueError(f"คำตอบข้อ {number} ต้องเป็นตัวเลข 1–{len(question.choices)}")
        scores[question.choices[answer - 1].archetype] += 1

    for planet, (first, second) in COMBINATION_PLANETS.items():
        if scores[first] >= 2 and scores[second] >= 2:
            scores[planet] = min(scores[first], scores[second]) + 1
    return scores


def determine_solar_twin(scores: dict[str, int]) -> Planet:
    """คืนดาวที่คะแนนสูงสุด; หากเสมอกันใช้ลำดับดาวใน PLANETS."""
    if set(scores) != set(PLANETS):
        raise ValueError("คะแนนต้องมีดาวเคราะห์ครบทั้ง 9 ดวง")
    return PLANETS[max(PLANETS, key=lambda key: scores[key])]


def _ask_question(question: Question, number: int, input_fn: InputFunction, output_fn: OutputFunction) -> int | None:
    output_fn(f"\nข้อ {number}/{len(QUESTIONS)}: {question.text}")
    for index, choice in enumerate(question.choices, start=1):
        output_fn(f"  {index}. {choice.text}")

    choice_range = f"1–{len(question.choices)}"
    while True:
        try:
            answer = input_fn(f"เลือก {choice_range} (หรือพิมพ์ q เพื่อออก): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            output_fn("")
            return None
        if answer in {"q", "quit", "exit"}:
            return None
        if answer.isdigit() and 1 <= int(answer) <= len(question.choices):
            return int(answer)
        output_fn(f"  ⚠ กรุณาเลือกตัวเลข {choice_range} หรือพิมพ์ q เพื่อออก")


def format_result(scores: dict[str, int]) -> str:
    solar_twin = determine_solar_twin(scores)
    score_text = " | ".join(f"{PLANETS[key].name}: {scores[key]}" for key in PLANETS)
    return (
        "\n" + "=" * 58 + "\n"
        f"ผลลัพธ์ของคุณ: {solar_twin.emoji} {solar_twin.thai_name} ({solar_twin.name})\n"
        + "=" * 58
        + f"\n{solar_twin.description}\n\n{solar_twin.strength}\n\nคะแนน: {score_text}\n"
    )


def _shorten(text: str, limit: int = 220) -> str:
    """ตัดคำอธิบายยาวสำหรับการแสดงผลใน terminal."""
    return text if len(text) <= limit else f"{text[:limit].rsplit(' ', 1)[0]}..."


def show_nasa_image(
    planet: Planet,
    output_fn: OutputFunction,
    image_search: ImageSearchFunction | None = None,
) -> None:
    """ค้นและแสดงภาพ NASA ที่เกี่ยวกับดาวผลลัพธ์ โดยไม่ทำให้ Quiz ล้มเมื่อ API มีปัญหา."""
    if image_search is None:
        try:
            from api.nasa_images import NasaImageError, search_planet_image

            image_search = search_planet_image
        except ModuleNotFoundError:
            output_fn("\n📷 ข้ามภาพ NASA: ยังไม่ได้ติดตั้ง dependency ของโปรเจกต์")
            return
        except ImportError:
            output_fn("\n📷 ข้ามภาพ NASA: ไม่สามารถโหลดตัวเชื่อมต่อ API ได้")
            return

        try:
            image = image_search(planet.name)
        except NasaImageError as error:
            output_fn(f"\n📷 โหลดภาพ NASA ของ {planet.name} ไม่สำเร็จ: {error}")
            return
    else:
        try:
            image = image_search(planet.name)
        except Exception:
            output_fn(f"\n📷 โหลดภาพ NASA ของ {planet.name} ไม่สำเร็จ")
            return

    if image is None:
        output_fn(f"\n📷 ไม่พบภาพ NASA สำหรับ {planet.name} ในขณะนี้")
        return

    output_fn(f"\n📷 NASA Image for {planet.name}")
    output_fn(f"ชื่อภาพ: {image.title}")
    output_fn(f"คำอธิบาย: {_shorten(image.description)}")
    if image.preview_url:
        output_fn(f"ลิงก์ภาพ: {image.preview_url}")
    output_fn(f"หน้า NASA: {image.page_url}")


def run_cosmic_twin(
    input_fn: InputFunction = input,
    output_fn: OutputFunction = print,
    image_search: ImageSearchFunction | None = None,
) -> None:
    """Entry point ของคำสั่ง `cosmic-twin` (เรียกจาก main.py)."""
    output_fn("\n🪐 YOUR SOLAR TWIN — ค้นหาดาวคู่ใจของคุณในระบบสุริยะ")
    output_fn("ตอบคำถาม 6 ข้อ โดยแต่ละข้อมี 6 ตัวเลือก")
    answers: list[int] = []
    for number, question in enumerate(QUESTIONS, start=1):
        answer = _ask_question(question, number, input_fn, output_fn)
        if answer is None:
            output_fn("\nออกจาก Solar Twin แล้ว แล้วพบกันใหม่ในจักรวาล ✨")
            return
        answers.append(answer)
    scores = calculate_scores(answers)
    solar_twin = determine_solar_twin(scores)
    output_fn(format_result(scores))
    show_nasa_image(solar_twin, output_fn, image_search)


if __name__ == "__main__":
    run_cosmic_twin()
