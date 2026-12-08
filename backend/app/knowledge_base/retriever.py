"""Grounded RAG Retriever over Avengers Hospital Knowledge Base.

Indexes structured hospital documents (hospital info, departments, doctors, lab/diagnostic/pharmacy/billing
services, and bilingual EN+TA FAQs) using hybrid word + character n-gram TF-IDF so both English and Tamil
queries retrieve accurate, source-attributed documents with zero invented facts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.app.knowledge_base.loader import load_hospital_knowledge_base


@dataclass
class KBDocument:
    doc_id: str
    source_id: str
    category: str
    title: str
    text_en: str
    text_ta: str
    search_blob: str


def _build_documents() -> list[KBDocument]:
    kb = load_hospital_knowledge_base()
    hosp = kb["hospital"]
    depts = kb["departments"]["departments"]
    doctors = kb["doctors"]["doctors"]
    services = kb["services"]
    faqs = kb["faqs"]["faqs"]

    docs: list[KBDocument] = []

    # 1. Core Hospital Overview, Location, Parking, Visiting Hours, Contacts
    docs.append(
        KBDocument(
            doc_id="KB_HOSP_OVERVIEW",
            source_id="HOSPITAL_INFO_001",
            category="hospital_intro",
            title="Avengers Hospital Overview, Address & Contacts",
            text_en=(
                f"{hosp['hospital_name']} ('{hosp['tagline']}') is located at {hosp['location']['address']} "
                f"({hosp['location']['landmark']}). General Reception: {hosp['contacts']['general_reception']}. "
                f"Appointment Desk: {hosp['contacts']['appointment_desk']}. "
                f"Outpatient hours: {hosp['visiting_hours']['outpatient_hours']}. "
                f"Email: {hosp['contacts']['email']}."
            ),
            text_ta=(
                f"{hosp['hospital_name_ta']} ('{hosp['tagline_ta']}') முகவரி: {hosp['location']['address_ta']}. "
                f"வரவேற்பு: {hosp['contacts']['general_reception']}."
            ),
            search_blob=(
                f"Avengers Hospital overview address location landmark contact reception email hours "
                f"அவெஞ்சர்ஸ் மருத்துவமனை முகவரி தொலைபேசி நேரம் {hosp['location']['address']} {hosp['location']['address_ta']}"
            ),
        )
    )

    docs.append(
        KBDocument(
            doc_id="KB_VISITING_PARKING",
            source_id="HOSPITAL_INFO_001",
            category="visiting_hours",
            title="Visiting Hours, Parking & Accessibility Facilities",
            text_en=(
                f"General ward visiting hours: {hosp['visiting_hours']['general_wards']}. "
                f"ICU visiting hours: {hosp['visiting_hours']['icu_critical_care']}. "
                f"Parking: {hosp['location']['parking']['summary']} Accessible bays: {hosp['location']['parking']['accessibility_bays']} "
                f"Facilities: {', '.join(hosp['facilities'])}."
            ),
            text_ta=(
                f"{hosp['visiting_hours']['general_wards_ta']}. {hosp['visiting_hours']['icu_critical_care_ta']}. "
                f"{hosp['location']['parking']['summary_ta']}"
            ),
            search_blob=(
                "visiting hours ward ICU parking basement B1 B2 wheelchair accessible cafeteria food wait lounge hospital facilities ambulance bay "
                "பார்வையாளர் நேரம் வாகன நிறுத்துமிடம் பார்க்கிங் சக்கர நாற்காலி வசதிகள்"
            ),
        )
    )

    docs.append(
        KBDocument(
            doc_id="KB_ADMISSION_DISCHARGE",
            source_id="ADMISSION_POLICY_001",
            category="admission",
            title="Inpatient Admission & Discharge Procedures",
            text_en=(
                "Admission steps: " + " ".join(hosp["admission_procedure"]["steps"]) + " "
                "Discharge steps: " + " ".join(hosp["discharge_procedure"]["steps"])
            ),
            text_ta=(
                "உள்நோயாளி அனுமதி: " + " ".join(hosp["admission_procedure"]["steps_ta"]) + " "
                "டிஸ்சார்ஜ்: " + " ".join(hosp["discharge_procedure"]["steps_ta"])
            ),
            search_blob=(
                "admission inpatient registration wristband room category discharge summary clearance billing "
                "அட்மிஷன் உள்நோயாளி அனுமதி டிஸ்சார்ஜ் நடைமுறை"
            ),
        )
    )

    docs.append(
        KBDocument(
            doc_id="KB_EMERGENCY",
            source_id="EMERGENCY_POLICY_001",
            category="emergency_assistance",
            title="Emergency & Trauma Wing",
            text_en=(
                f"{hosp['emergency_instructions']['location']} (24/7). "
                f"Sample Demo Contact: {hosp['contacts']['emergency_desk']}. "
                + " ".join(hosp["emergency_instructions"]["action_steps"])
            ),
            text_ta=(
                f"{hosp['emergency_instructions']['warning_ta']} "
                f"அவசர பிரிவு: தரைத்தளம், வடக்கு நுழைவாயில் ({hosp['contacts']['emergency_desk']})."
            ),
            search_blob=(
                "emergency trauma chest pain breathing unconscious ambulance 24/7 north gate "
                "அவசர சிகிச்சை பிரிவு நெஞ்சு வலி மூச்சுத் திணறல்"
            ),
        )
    )

    # 2. Departments summary + individual departments
    dept_names = ", ".join(d["name"] for d in depts)
    dept_names_ta = ", ".join(d["name_ta"] for d in depts)
    docs.append(
        KBDocument(
            doc_id="KB_DEPT_ALL",
            source_id="DEPT_ALL_001",
            category="departments",
            title="All Avengers Hospital Departments",
            text_en=f"Avengers Hospital has {len(depts)} demonstration departments: {dept_names}.",
            text_ta=f"அவெஞ்சர்ஸ் மருத்துவமனையில் {len(depts)} துறைகள் உள்ளன: {dept_names_ta}.",
            search_blob=f"departments list specialties clinical wings {dept_names} துறைகள் பிரிவுகள் {dept_names_ta}",
        )
    )

    for d in depts:
        docs.append(
            KBDocument(
                doc_id=f"KB_DEPT_{d['id'].upper()}",
                source_id=d["source_id"],
                category="departments",
                title=f"{d['name']} Department",
                text_en=(
                    f"{d['name']} Department ({d['floor']}), Head: {d['head_doctor']}, Timings: {d['timings']}. "
                    f"{d['description']} Services: {', '.join(d['services'])}."
                ),
                text_ta=(
                    f"{d['name_ta']} ({d['floor_ta']}), தலைவர்: {d['head_doctor']}, நேரம்: {d['timings']}. "
                    f"{d['description_ta']}"
                ),
                search_blob=f"{d['name']} {d['name_ta']} {d['floor']} {d['floor_ta']} {d['head_doctor']} {' '.join(d['services'])} {d['description']} {d['description_ta']}",
            )
        )

    # 3. Doctors
    for doc in doctors:
        docs.append(
            KBDocument(
                doc_id=f"KB_{doc['id']}",
                source_id=doc["source_id"],
                category="doctor_schedules",
                title=f"{doc['name']} ({doc['department']})",
                text_en=(
                    f"{doc['name']} — {doc['department']} ({doc['specialty']}), {doc['qualification']}, "
                    f"{doc['experience_years']} yrs experience, Languages: {', '.join(doc['languages'])}. "
                    f"Days: {', '.join(doc['consultation_days'])}. Timings: {doc['consultation_timings']}. "
                    f"Room: {doc['room']}. Status: {doc['demo_availability_status']}."
                ),
                text_ta=(
                    f"{doc['name_ta']} ({doc['department']} - {doc['specialty_ta']}), அறை: {doc['room']}, "
                    f"நேரம்: {doc['consultation_timings']}, மொழிகள்: தமிழ், ஆங்கிலம்."
                ),
                search_blob=(
                    f"{doc['name']} {doc['name_ta']} {doc['department']} {doc['specialty']} {doc['specialty_ta']} "
                    f"doctor cardiologist neurologist orthopaedic paediatrician dermatologist available today timings "
                    f"மருத்துவர் டாக்டர் இதயவியல் நரம்பியல் எலும்பியல் குழந்தைகள் தோல்"
                ),
            )
        )

    # 4. Appointments, Labs, Diagnostics, Pharmacy, Billing/Insurance
    appts = services["appointments"]
    docs.append(
        KBDocument(
            doc_id="KB_APPOINTMENTS",
            source_id=appts["source_id"],
            category="appointments",
            title="Appointments, Required Documents & Cancellation",
            text_en=(
                "Booking procedure: " + " ".join(appts["booking_procedure"]) + " "
                "Required documents: " + ", ".join(appts["required_documents"]) + ". "
                "Cancellation/rescheduling: " + appts["cancellation_rescheduling"]
            ),
            text_ta=(
                "முன்பதிவு முறை: " + " ".join(appts["booking_procedure_ta"]) + " "
                "ஆவணங்கள்: " + ", ".join(appts["required_documents_ta"]) + ". "
                "ரத்து/மாற்றம்: " + appts["cancellation_rescheduling_ta"]
            ),
            search_blob=(
                "appointment book schedule consultation cancel reschedule walk-in documents photo ID cardiologist "
                "சந்திப்பு முன்பதிவு நேரம் மாற்றம் ரத்து ஆவணங்கள்"
            ),
        )
    )

    lab = services["laboratory"]
    test_lines = "; ".join(f"{t['name']} (Prep: {t['preparation']}; Turnaround: {t['turnaround']})" for t in lab["tests"])
    test_lines_ta = "; ".join(f"{t['name_ta']} ({t['preparation_ta']})" for t in lab["tests"])
    docs.append(
        KBDocument(
            doc_id="KB_LABORATORY",
            source_id=lab["source_id"],
            category="laboratory_tests",
            title="Clinical Laboratory Tests & Preparation",
            text_en=f"Laboratory ({lab['location']}), Hours: {lab['hours']}. Tests: {test_lines}.",
            text_ta=f"ஆய்வகம் ({lab['location_ta']}), நேரம்: {lab['hours_ta']}. பரிசோதனைகள்: {test_lines_ta}.",
            search_blob=(
                "laboratory lab blood test CBC glucose HbA1c lipid profile thyroid TSH LFT KFT urine culture fasting "
                "ஆய்வகம் ரத்தப் பரிசோதனை சர்க்கரை கொழுப்பு தைராய்டு வெறும் வயிறு"
            ),
        )
    )

    diag = services["diagnostics"]
    diag_lines = "; ".join(f"{s['name']} ({s['location']}; Prep: {s['preparation']})" for s in diag["services"])
    docs.append(
        KBDocument(
            doc_id="KB_DIAGNOSTICS",
            source_id=diag["source_id"],
            category="diagnostic_services",
            title="Imaging & Cardiac Diagnostics",
            text_en=f"Diagnostics ({diag['location']}), Hours: {diag['hours']}. Services: {diag_lines}.",
            text_ta=f"நோயறிதல் & ஸ்கேன் ({diag['location_ta']}), நேரம்: {diag['hours']}. ECG, Echo, X-Ray, Ultrasound, CT, MRI.",
            search_blob="diagnostic imaging radiology ECG echo echocardiogram X-Ray ultrasound CT MRI scan contrast metal ஸ்கேன் எக்ஸ்-ரே",
        )
    )

    pharm = services["pharmacy"]
    docs.append(
        KBDocument(
            doc_id="KB_PHARMACY",
            source_id=pharm["source_id"],
            category="pharmacy",
            title="24/7 Hospital Pharmacy",
            text_en=f"Pharmacy Location: {pharm['location']}. Hours: {pharm['hours']}. Contact: {pharm['contact']}. Policies: {' '.join(pharm['policies'])}",
            text_ta=f"மருந்தகம்: {pharm['location_ta']}. நேரம்: {pharm['hours_ta']}. {' '.join(pharm['policies_ta'])}",
            search_blob="pharmacy medicines prescription over the counter 24 hours east wing மருந்தகம் மருந்து சீட்டு",
        )
    )

    ins = services["insurance_billing"]
    docs.append(
        KBDocument(
            doc_id="KB_INSURANCE_BILLING",
            source_id=ins["source_id"],
            category="insurance",
            title="Billing, Insurance Providers & Cashless Treatment",
            text_en=(
                f"Desk: {ins['desk_location']}, Hours: {ins['hours']}, Contact: {ins['contact']}. "
                f"Accepted demo insurance providers: {', '.join(ins['accepted_insurance_providers'])}. "
                f"Cashless procedure: {' '.join(ins['cashless_procedure'])} "
                f"Payment methods: {', '.join(ins['payment_methods'])}."
            ),
            text_ta=(
                f"பில்லிங் & காப்பீடு: {ins['desk_location_ta']}. "
                f"ஏற்கப்படும் காப்பீடுகள்: {', '.join(ins['accepted_insurance_providers'])}. "
                f"பணமில்லா சிகிச்சை: {' '.join(ins['cashless_procedure_ta'])}"
            ),
            search_blob=(
                "insurance TPA cashless pre-authorization billing payment UPI card itemized bill reimbursement ShieldGuard StarkCare Asgard "
                "காப்பீடு பணமில்லா சிகிச்சை பில்லிங் கட்டணம் ரசீது"
            ),
        )
    )

    # 5. Direct bilingual FAQs
    for faq in faqs:
        docs.append(
            KBDocument(
                doc_id=f"KB_{faq['id']}",
                source_id=faq["source_id"],
                category=faq["category"],
                title=faq["question_en"],
                text_en=faq["answer_en"],
                text_ta=faq["answer_ta"],
                search_blob=f"{faq['question_en']} {faq['answer_en']} {faq['question_ta']} {faq['answer_ta']}",
            )
        )

    return docs


class KnowledgeBaseRetriever:
    """Singleton hybrid TF-IDF (word + char_wb) retriever for English and Tamil queries."""

    def __init__(self) -> None:
        self.documents = _build_documents()
        corpus = [d.search_blob for d in self.documents]
        self.word_vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, stop_words="english")
        self.char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True)
        self.word_matrix = self.word_vec.fit_transform(corpus)
        self.char_matrix = self.char_vec.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 3, min_score: float = 0.14) -> list[dict[str, Any]]:
        cleaned = re.sub(r"\s+", " ", query.strip())
        if not cleaned:
            return []
        has_tamil = bool(re.search(r"[\u0B80-\u0BFF]", cleaned))
        qw = self.word_vec.transform([cleaned])
        qc = self.char_vec.transform([cleaned])
        w_scores = (self.word_matrix @ qw.T).toarray().ravel()
        c_scores = (self.char_matrix @ qc.T).toarray().ravel()
        combined = (0.45 * w_scores + 0.55 * c_scores) if has_tamil else (0.75 * w_scores + 0.25 * c_scores)

        ranked_idx = np.argsort(combined)[::-1]
        results: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        for idx in ranked_idx:
            score = float(combined[idx])
            w_sc = float(w_scores[idx])
            if not has_tamil and w_sc < 0.08:
                continue
            if score < min_score:
                continue
            doc = self.documents[int(idx)]
            if doc.doc_id in seen_ids:
                continue
            seen_ids.add(doc.doc_id)
            results.append(
                {
                    "doc_id": doc.doc_id,
                    "source_id": doc.source_id,
                    "category": doc.category,
                    "title": doc.title,
                    "text_en": doc.text_en,
                    "text_ta": doc.text_ta,
                    "score": round(score, 4),
                }
            )
            if len(results) >= top_k:
                break
        return results


_RETRIEVER_INSTANCE: KnowledgeBaseRetriever | None = None


def get_retriever() -> KnowledgeBaseRetriever:
    global _RETRIEVER_INSTANCE
    if _RETRIEVER_INSTANCE is None:
        _RETRIEVER_INSTANCE = KnowledgeBaseRetriever()
    return _RETRIEVER_INSTANCE
