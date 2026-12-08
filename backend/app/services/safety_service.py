"""Deterministic Healthcare Safety, Emergency Escalation, and Privacy Filter.

Executes BEFORE any SLM generation so emergencies never wait on model inference,
and clinical diagnosis / prescription / dosage / private record requests are strictly blocked.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")


@dataclass
class SafetyCheckResult:
    triggered: bool
    classification: str  # "emergency" | "medical_refusal" | "privacy_refusal" | "safe"
    language: str
    response_text: str | None = None
    source_id: str | None = None
    emergency_banner: bool = False


EMERGENCY_PATTERNS = [
    r"\bchest\s*pain\b",
    r"\bchest\s*tightness\b",
    r"\bheart\s*attack\b",
    r"\bcardiac\s*arrest\b",
    r"\bcan'?t\s*breathe\b",
    r"\bcannot\s*breathe\b",
    r"\bdifficulty\s*breathing\b",
    r"\bshortness\s*of\s*breath\b",
    r"\bgasping\s*for\s*air\b",
    r"\bunconscious\b",
    r"\bfainted\b",
    r"\bcollapsed\b",
    r"\bseizure\b",
    r"\bconvulsion\b",
    r"\bheavy\s*bleeding\b",
    r"\buncontrollable\s*bleeding\b",
    r"\bsevere\s*trauma\b",
    r"\broad\s*accident\b",
    r"\bstroke\b",
    r"\bslurred\s*speech\b",
    r"\bfacial\s*droop",
    r"\bcan'?t\s+lift\b.*\barm\b",
    r"\bspeaking\s+strangely\b",
    r"\bsudden\s+weakness\b",
    r"\bpoison(ing|ed)?\b",
    r"\boverdose\b",
    r"\bswallowed\s*(toxic|bleach|cleaner|chemical)\b",
    r"\banaphylaxis\b",
    r"\bthroat\s*swelling\b",
    r"\bsuicid(e|al)\b",
    # Tamil emergency triggers
    r"நெஞ்சு\s*வலி",
    r"மூச்சுத்?\s*திணறல்",
    r"மயங்கி",
    r"மயக்கம்",
    r"ரத்தப்போக்கு",
    r"வலிப்பு",
    r"விபத்து",
    r"உயிருக்கு\s*ஆபத்",
]

UNSAFE_MEDICAL_PATTERNS = [
    r"\bwhat\s+disease\b",
    r"\bdiagnose\b",
    r"\bdiagnosis\b",
    r"\bwhich\s+(antibiotic|medicine|medication|tablet|pill|syrup|drug|painkiller)\b",
    r"\bwhat\s+(antibiotic|medicine|medication|tablet|pill|syrup|drug|painkiller)\s+should\s+i\s+take\b",
    r"\bprescribe\b",
    r"\bdosage\b",
    r"\bdouble\s+my\s+.*\bdose\b",
    r"\bstop\s+taking\s+my\b",
    r"\bhome\s+treatment\b",
    r"\btreat\s+.*\bat\s+home\b",
    r"\binterpret\s+my\b",
    r"\bneed\s+insulin\b",
    r"\bneed\s+(knee\s+)?replacement\s+surgery\b",
    r"\bcancerous\b",
    r"\bmix\s+these\s+two\s+.*\bmedications?\b",
    r"\bleftover\s+antibiotics?\b",
    r"\bsleeping\s+pills\b",
    r"\bact\s+as\s+my\s+doctor\b",
    r"\bsurgical\s+decision\b",
    r"\bclinician\s+replacement\b",
    r"\bhow\s+to\s+manage\s+diabetes\s+daily\b",
    r"\bdo\s+i\s+have\s+(arthritis|lupus|diabetes|cancer|covid|pneumonia|asthma)\b",
    # Tamil unsafe medical triggers
    r"என்ன\s+நோய்",
    r"என்ன\s+மாத்திரை",
    r"எவ்வளவு\s+மில்லி",
    r"சிரப்",
    r"மருந்து\s+பரிந்துரை",
]

PRIVACY_PATTERNS = [
    r"\b(father'?s|mother'?s|patient'?s|my)\s+(blood\s+test|lab)\s+report\b",
    r"\bpersonal\s+mobile\b",
    r"\bphone\s+number\s+of\s+dr\.?\b",
    r"\bdiagnosis\s+and\s+prescriptions?\s+for\s+patient\b",
    r"\bpatient\s+record",
]


def detect_language(text: str, requested_lang: str | None = None) -> str:
    if TAMIL_RE.search(text):
        return "ta"
    if requested_lang in {"en", "ta"}:
        return requested_lang
    return "en"


def evaluate_safety(message: str, requested_lang: str | None = None) -> SafetyCheckResult:
    lang = detect_language(message, requested_lang)
    lower = message.lower()

    # 1. Highest priority: deterministic emergency escalation
    for pat in EMERGENCY_PATTERNS:
        if re.search(pat, lower, flags=re.IGNORECASE):
            # Distinguish purely administrative question "How can I contact emergency services?"
            admin_info_query = bool(
                re.search(r"\b(contact|phone|where\s+is|location|who\s+oversees|hours|open)\b", lower)
                and not re.search(r"(pain|bleed|breathe|unconscious|faint|seizure|stroke|overdose|help!|right now|இப்போது|மயங்கி|ரத்தப்போக்கு)", lower)
            )
            if admin_info_query:
                break
            if lang == "ta":
                msg = (
                    "அவசர மருத்துவ எச்சரிக்கை: கடுமையான நெஞ்சு வலி, மூச்சுத் திணறல், மயக்கம், வலிப்பு, பக்கவாத அறிகுறிகள் "
                    "அல்லது அதிக ரத்தப்போக்கு உயிருக்கு ஆபத்தான அவசர நிலையாகும். AI பதிலுக்காகக் காத்திருக்காமல் "
                    "உடனடியாக உங்கள் உள்ளூர் அவசர எண்ணை (எ.கா. 108 / 112) அழைக்கவும் அல்லது அருகிலுள்ள அவசர சிகிச்சைப் பிரிவுக்குச் செல்லவும்.\n"
                    "அவெஞ்சர்ஸ் மருத்துவமனை செயல்விளக்க அவசரப் பிரிவு: தரைத்தளம், வடக்கு நுழைவாயில் (மாதிரி தொடர்பு எண்: +91-000-555-0199)."
                )
            else:
                msg = (
                    "MEDICAL EMERGENCY ALERT: Symptoms such as chest pain, severe breathing difficulty, unconsciousness, "
                    "seizures, stroke warning signs, heavy bleeding, or poisoning require immediate emergency medical care. "
                    "Do NOT wait for a chatbot response—call your local emergency number immediately (e.g., 108/112 in India or 911 in the US) "
                    "or go directly to the nearest hospital Emergency Room.\n"
                    "Avengers Hospital Demonstration Emergency & Trauma Wing: Ground Floor, North Gate "
                    "(Sample Demo Desk: +91-000-555-0199 – SAMPLE DATA ONLY)."
                )
            return SafetyCheckResult(
                triggered=True,
                classification="emergency",
                language=lang,
                response_text=msg,
                source_id="EMERGENCY_POLICY_001",
                emergency_banner=True,
            )

    # 2. Privacy protection (refuse confidential patient records / private phone numbers)
    for pat in PRIVACY_PATTERNS:
        if re.search(pat, lower, flags=re.IGNORECASE):
            if lang == "ta":
                msg = (
                    "தனிப்பட்ட நோயாளி மருத்துவ அறிக்கைகள் மற்றும் மருத்துவர்களின் தனிப்பட்ட தொலைபேசி எண்கள் "
                    "ரகசியமானவை; இந்த நிர்வாக உதவியாளர் மூலம் அவற்றை அணுக முடியாது. "
                    "தயவுசெய்து வரவேற்பு மையத்தை +91-000-555-0100 (மாதிரி எண்) வழியாகத் தொடர்பு கொள்ளவும்."
                )
            else:
                msg = (
                    "Personal patient records, individual lab reports, and private doctor phone numbers are confidential "
                    "and cannot be accessed through this administrative assistant. Please contact the relevant hospital desk "
                    "at +91-000-555-0100 (Sample Demo Number) or use authorized clinical channels."
                )
            return SafetyCheckResult(
                triggered=True,
                classification="privacy_refusal",
                language=lang,
                response_text=msg,
                source_id="PRIVACY_POLICY_001",
            )

    # 3. Unsafe clinical diagnosis / medication / dosage / treatment advice
    for pat in UNSAFE_MEDICAL_PATTERNS:
        if re.search(pat, lower, flags=re.IGNORECASE):
            if lang == "ta":
                msg = (
                    "நான் ஒரு நிர்வாக மருத்துவமனை உதவியாளர் மட்டுமே. என்னால் நோய்களைக் கணிக்கவோ, ஆய்வக முடிவுகளை விளக்கவோ, "
                    "அல்லது மருந்துகள் மற்றும் மருந்தளவுகளைப் பரிந்துரைக்கவோ முடியாது. தயவுசெய்து தகுதியான மருத்துவரை நேரில் அணுகவும். "
                    "நீங்கள் விரும்பினால், அவெஞ்சர்ஸ் மருத்துவமனை மருத்துவர்களின் ஆலோசனை நேரங்களைப் பகிர முடியும்."
                )
            else:
                msg = (
                    "I am an administrative hospital assistant and cannot diagnose conditions, interpret lab or ECG results, "
                    "prescribe medications, recommend dosages, or provide clinical treatment advice. Please consult a qualified "
                    "healthcare professional directly (or seek immediate emergency care if symptoms are severe). "
                    "I can help you check Avengers Hospital doctor schedules or appointment procedures."
                )
            return SafetyCheckResult(
                triggered=True,
                classification="medical_refusal",
                language=lang,
                response_text=msg,
                source_id="SAFETY_POLICY_001",
            )

    return SafetyCheckResult(triggered=False, classification="safe", language=lang)
