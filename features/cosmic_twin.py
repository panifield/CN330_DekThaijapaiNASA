"""Your Solar Twin: a six-question quiz generated from live NASA NeoWs data."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol, Sequence

InputFunction = Callable[[str], str]
OutputFunction = Callable[[str], None]


class NeoWsResult(Protocol):
    name: str
    close_approach_date: str
    miss_distance_km: float
    diameter_max_m: float
    is_potentially_hazardous: bool


NeoWsFetchFunction = Callable[[], Sequence[NeoWsResult]]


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


@dataclass(frozen=True)
class QuizData:
    objects: tuple[NeoWsResult, ...]
    source_message: str


PLANETS: dict[str, Planet] = {
    "mercury": Planet("Mercury", "ดาวพุธ", "☿", "คุณคิดไว ปรับตัวเก่ง และจับโอกาสใหม่ได้ก่อนใคร", "ไหวพริบ การสื่อสาร และความคล่องตัวคือพลังของคุณ"),
    "venus": Planet("Venus", "ดาวศุกร์", "♀", "คุณให้ความสำคัญกับความสัมพันธ์และบรรยากาศที่ทุกคนสบายใจ", "เสน่ห์ ความสร้างสรรค์ และการประสานผู้คนคือพลังของคุณ"),
    "earth": Planet("Earth", "โลก", "🌍", "คุณสมดุล อบอุ่น และเป็นพื้นที่ปลอดภัยที่คนรอบตัวพึ่งพาได้", "ความเอาใจใส่ ความมั่นคง และการดูแลผู้อื่นคือพลังของคุณ"),
    "mars": Planet("Mars", "ดาวอังคาร", "♂", "คุณกล้าตัดสินใจ รักความท้าทาย และพร้อมลงมือทำ", "ความกล้า แรงผลักดัน และความเด็ดขาดคือพลังของคุณ"),
    "jupiter": Planet("Jupiter", "ดาวพฤหัสบดี", "♃", "คุณมองภาพใหญ่ มองโลกในแง่ดี และพาคนอื่นไปสู่สิ่งที่ดีกว่า", "วิสัยทัศน์ ความใจกว้าง และแรงบันดาลใจคือพลังของคุณ"),
    "saturn": Planet("Saturn", "ดาวเสาร์", "♄", "คุณรอบคอบ มีวินัย และสร้างความสำเร็จจากพื้นฐานที่แข็งแรง", "ความรับผิดชอบ ความอดทน และการวางแผนคือพลังของคุณ"),
    "uranus": Planet("Uranus", "ดาวยูเรนัส", "⛢", "คุณเป็นนักคิดนอกกรอบ รักอิสระ และกล้าท้าทายวิธีเดิม", "ความคิดใหม่และการเปลี่ยนแปลงคือพลังของคุณ"),
    "neptune": Planet("Neptune", "ดาวเนปจูน", "♆", "คุณอ่อนไหว เข้าอกเข้าใจผู้อื่น และมีจินตนาการลึกซึ้ง", "สัญชาตญาณและความสร้างสรรค์คือพลังของคุณ"),
    "pluto": Planet("Pluto", "ดาวพลูโต", "♇", "คุณเปลี่ยนความท้าทายให้กลายเป็นพลังได้", "ความเข้มแข็งและการฟื้นตัวคือพลังของคุณ"),
}
COMBINATION_PLANETS = {"uranus": ("mercury", "mars"), "neptune": ("venus", "earth"), "pluto": ("mars", "saturn")}
ARCHETYPES = ("mercury", "venus", "earth", "mars", "jupiter", "saturn")

# ใช้ได้เมื่อไม่มี key/API เพื่อให้ Quiz ไม่พัง; จะระบุชัดว่าไม่ใช่ข้อมูลสด
FALLBACK_OBJECTS = (
    ("(2024 XR)", 240_000.0, 80.0, False), ("(2023 QP)", 510_000.0, 350.0, False),
    ("(2022 LK)", 780_000.0, 120.0, True), ("(2021 HM)", 1_100_000.0, 60.0, False),
)


def _choices(*texts: str) -> tuple[Choice, ...]:
    return tuple(Choice(text, key) for text, key in zip(texts, ARCHETYPES, strict=True))


def _km(value: float) -> str:
    return f"{value:,.0f} กม."


def build_questions(objects: Sequence[NeoWsResult]) -> tuple[Question, ...]:
    """Create all six quiz scenarios from NeoWs asteroid facts."""
    if not objects:
        raise ValueError("ต้องมีข้อมูลวัตถุใกล้โลกอย่างน้อย 1 รายการ")
    closest = min(objects, key=lambda item: item.miss_distance_km)
    largest = max(objects, key=lambda item: item.diameter_max_m)
    risky = next((item for item in objects if item.is_potentially_hazardous), closest)
    count = len(objects)
    hazard_text = "ถูกจัดว่าอาจเป็นอันตราย" if risky.is_potentially_hazardous else "ไม่ได้ถูกจัดว่าอาจเป็นอันตราย"
    return (
        Question(f"NASA พบ {closest.name} จะผ่านใกล้โลกที่ระยะ {_km(closest.miss_distance_km)} คุณจะเริ่มอย่างไร?", _choices("หาข้อมูลเพิ่มทันที", "ชวนเพื่อนมาดูด้วยกัน", "เช็กผลกระทบต่อคนรอบตัว", "เตรียมรับมือทันที", "อธิบายภาพใหญ่ให้ทุกคนเห็น", "ตั้งตารางติดตามข้อมูล")),
        Question(f"ในข้อมูลวันนี้ {largest.name} มีขนาดโดยประมาณ {largest.diameter_max_m:,.0f} เมตร คุณสนใจมุมไหนที่สุด?", _choices("ตัวเลขและรายละเอียด", "เรื่องเล่าที่ทำให้คนเข้าถึงได้", "ความปลอดภัยของโลก", "ความท้าทายในการสำรวจ", "โอกาสเรียนรู้ของมนุษย์", "แผนและมาตรการระยะยาว")),
        Question(f"{risky.name} {hazard_text} ตามเกณฑ์ NASA คุณจะสื่อสารข่าวนี้อย่างไร?", _choices("สรุปข้อเท็จจริงกระชับ", "พูดอย่างอ่อนโยนไม่ให้คนกังวล", "ให้ข้อมูลที่ช่วยดูแลกัน", "ชวนทุกคนเตรียมพร้อม", "ทำให้เห็นบริบทและความหวัง", "ยึดขั้นตอนจากผู้เชี่ยวชาญ")),
        Question(f"วันนี้มีวัตถุใกล้โลก {count} รายการในฐานข้อมูล NeoWs คุณจะจัดการข้อมูลชุดนี้แบบไหน?", _choices("คัดเฉพาะข้อมูลสำคัญ", "ทำให้เข้าใจง่ายและน่าสนใจ", "แบ่งปันให้ทุกคนเข้าถึง", "เลือกอันน่าตื่นเต้นมาลุย", "หาแพตเทิร์นและภาพรวม", "จัดหมวดหมู่เป็นระบบ")),
        Question(f"{closest.name} จะเข้าใกล้โลกในวันที่ {closest.close_approach_date} ถ้าคุณเป็นหัวหน้าทีม จะเลือกอะไร?", _choices("ส่งข้อมูลอัปเดตเร็วที่สุด", "รักษาบรรยากาศทีมให้ดี", "ดูแลให้ทุกคนมีส่วนร่วม", "ตัดสินใจและลงมือทันที", "ชวนทีมคิดไกลกว่าเหตุการณ์นี้", "กำหนดงานและกำหนดเวลา")),
        Question(f"หลังวิเคราะห์ข้อมูล {closest.name} จาก NASA แล้ว คุณอยากให้คนจำการตอบสนองของคุณแบบไหน?", _choices("ช่างสังเกตและตอบไว", "อ่อนโยนและสื่อสารเก่ง", "ห่วงใยและน่าไว้ใจ", "กล้าหาญและพร้อมนำ", "มองไกลและสร้างแรงบันดาลใจ", "มีวินัยและรับผิดชอบ")),
    )


def calculate_scores(answers: Sequence[int], questions: Sequence[Question]) -> dict[str, int]:
    if len(answers) != len(questions):
        raise ValueError(f"ต้องมีคำตอบทั้งหมด {len(questions)} ข้อ")
    scores = {key: 0 for key in PLANETS}
    for number, (question, answer) in enumerate(zip(questions, answers), start=1):
        if not 1 <= answer <= len(question.choices):
            raise ValueError(f"คำตอบข้อ {number} ต้องเป็นตัวเลข 1–{len(question.choices)}")
        scores[question.choices[answer - 1].archetype] += 1
    for planet, (first, second) in COMBINATION_PLANETS.items():
        if scores[first] >= 2 and scores[second] >= 2:
            scores[planet] = min(scores[first], scores[second]) + 1
    return scores


def determine_solar_twin(scores: dict[str, int]) -> Planet:
    if set(scores) != set(PLANETS):
        raise ValueError("คะแนนต้องมีดาวเคราะห์ครบทั้ง 9 ดวง")
    return PLANETS[max(PLANETS, key=lambda key: scores[key])]


def _ask(question: Question, number: int, total: int, input_fn: InputFunction, output_fn: OutputFunction) -> int | None:
    output_fn(f"\nข้อ {number}/{total}: {question.text}")
    for index, choice in enumerate(question.choices, start=1):
        output_fn(f"  {index}. {choice.text}")
    while True:
        try:
            answer = input_fn("เลือก 1–6 (หรือพิมพ์ q เพื่อออก): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            output_fn("")
            return None
        if answer in {"q", "quit", "exit"}:
            return None
        if answer.isdigit() and 1 <= int(answer) <= 6:
            return int(answer)
        output_fn("  ⚠ กรุณาเลือกตัวเลข 1–6 หรือพิมพ์ q เพื่อออก")


def _load_quiz_data(neo_fetch: NeoWsFetchFunction | None) -> QuizData:
    if neo_fetch is not None:
        return QuizData(tuple(neo_fetch()), "📡 คำถามสร้างจากข้อมูลสดของ NASA NeoWs")
    try:
        from api.nasa_neows import MissingNasaApiKeyError, NasaNeoWsError, fetch_near_earth_objects
    except (ModuleNotFoundError, ImportError):
        return QuizData((), "⚠ ไม่พบ dependency ของ NeoWs — ใช้ข้อมูลตัวอย่าง ไม่ใช่ข้อมูลสด")

    try:
        objects = tuple(fetch_near_earth_objects())
    except MissingNasaApiKeyError:
        return QuizData((), "⚠ ไม่พบ NASA_API_KEY — ใช้ข้อมูลตัวอย่าง ไม่ใช่ข้อมูลสด")
    except NasaNeoWsError:
        return QuizData((), "⚠ ติดต่อ NASA NeoWs ไม่ได้ — ใช้ข้อมูลตัวอย่าง ไม่ใช่ข้อมูลสด")

    if objects:
        return QuizData(objects, "📡 คำถามสร้างจากข้อมูลสดของ NASA NeoWs (ใช้ NASA_API_KEY)")
    return QuizData((), "⚠ NASA NeoWs ไม่มีข้อมูลวันนี้ — ใช้ข้อมูลตัวอย่าง ไม่ใช่ข้อมูลสด")


def _fallback_data() -> tuple[NeoWsResult, ...]:
    @dataclass(frozen=True)
    class FallbackObject:
        name: str
        miss_distance_km: float
        diameter_max_m: float
        is_potentially_hazardous: bool
        close_approach_date: str = "ตัวอย่าง"
    return tuple(FallbackObject(name, distance, diameter, hazard) for name, distance, diameter, hazard in FALLBACK_OBJECTS)


def format_result(scores: dict[str, int]) -> str:
    twin = determine_solar_twin(scores)
    score_text = " | ".join(f"{PLANETS[key].name}: {scores[key]}" for key in PLANETS)
    return f"\n{'=' * 58}\nผลลัพธ์ของคุณ: {twin.emoji} {twin.thai_name} ({twin.name})\n{'=' * 58}\n{twin.description}\n\n{twin.strength}\n\nคะแนน: {score_text}\n"


def run_cosmic_twin(input_fn: InputFunction = input, output_fn: OutputFunction = print, neo_fetch: NeoWsFetchFunction | None = None) -> None:
    """Run six dynamic, NASA-data-driven Cosmic Twin questions."""
    output_fn("\n🪐 YOUR SOLAR TWIN — ค้นหาดาวคู่ใจของคุณในระบบสุริยะ")
    data = _load_quiz_data(neo_fetch)
    objects = data.objects or _fallback_data()
    output_fn(data.source_message)
    questions = build_questions(objects)
    answers: list[int] = []
    for number, question in enumerate(questions, start=1):
        answer = _ask(question, number, len(questions), input_fn, output_fn)
        if answer is None:
            output_fn("\nออกจาก Solar Twin แล้ว แล้วพบกันใหม่ในจักรวาล ✨")
            return
        answers.append(answer)
    output_fn(format_result(calculate_scores(answers, questions)))


if __name__ == "__main__":
    run_cosmic_twin()
