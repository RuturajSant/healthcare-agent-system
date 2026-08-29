import json
import asyncio
from abc import ABC, abstractmethod


class BaseLLMAdapter(ABC):
    """Abstract base for all LLM providers - supports any LLM backend."""

    @abstractmethod
    async def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        pass


class LiteLLMAdapter(BaseLLMAdapter):
    """Adapter using LiteLLM - supports OpenAI, Anthropic, Gemini, Azure, Bedrock, Ollama, vLLM."""

    def __init__(self, model_name: str):
        self.model_name = model_name

    async def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        import litellm
        response = await litellm.acompletion(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content


class MockLLMAdapter(BaseLLMAdapter):
    """Rule-based mock that simulates realistic clinical triage responses for demo/testing.
    
    Covers all 4 test cases: chest pain, fever/headache, medication rash, dizziness/blurred vision.
    """

    async def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        await asyncio.sleep(0.05)

        sys_lower = system_prompt.lower()
        user_lower = user_prompt.lower()

        is_cardio = "chest pain" in user_lower or "shortness of breath" in user_lower
        is_neuro = "dizziness" in user_lower or "blurred vision" in user_lower
        is_pharm = ("rash" in user_lower and "medication" in user_lower) or "amoxicillin" in user_lower
        is_gen = ("fever" in user_lower or "headache" in user_lower) and not is_cardio

        # ── Stage 1: Symptom Extraction ──
        if "extract" in sys_lower or ("symptom" in sys_lower and "triage" in sys_lower):
            if is_cardio:
                return json.dumps({
                    "extracted_symptoms": ["acute chest pain", "shortness of breath", "tightness radiating to left arm"],
                    "severity_score": 9,
                    "is_emergency": True,
                    "red_flags": ["Acute chest pain with radiation", "Dyspnea at rest", "Potential acute coronary syndrome"],
                    "distress_level": "critical",
                    "reasoning": "Presentation is consistent with acute coronary syndrome. Chest pain with radiation to the left arm combined with shortness of breath in a 55-year-old patient with hypertension history demands immediate cardiac evaluation. High risk of myocardial infarction."
                })
            elif is_neuro:
                return json.dumps({
                    "extracted_symptoms": ["sudden onset dizziness", "blurred vision", "balance difficulty"],
                    "severity_score": 7,
                    "is_emergency": False,
                    "red_flags": ["Sudden onset neurological symptoms", "Visual disturbance", "Balance impairment"],
                    "distress_level": "high",
                    "reasoning": "Sudden onset dizziness with visual disturbance in a 62-year-old diabetic patient raises concern for cerebrovascular event (TIA/stroke), vestibular disorder, or diabetic neuropathy. Requires urgent neurological evaluation."
                })
            elif is_pharm:
                return json.dumps({
                    "extracted_symptoms": ["cutaneous rash", "pruritus", "erythematous patches on arms"],
                    "severity_score": 3,
                    "is_emergency": False,
                    "red_flags": ["Drug hypersensitivity reaction"],
                    "distress_level": "low",
                    "reasoning": "Skin rash developing after initiation of Amoxicillin is consistent with a Type IV hypersensitivity (delayed drug reaction). No signs of anaphylaxis or Stevens-Johnson syndrome. Requires medication review and possible drug substitution."
                })
            elif is_gen:
                return json.dumps({
                    "extracted_symptoms": ["persistent fever (101°F)", "severe headache", "body aches", "malaise"],
                    "severity_score": 4,
                    "is_emergency": False,
                    "red_flags": [],
                    "distress_level": "moderate",
                    "reasoning": "Three-day history of fever with headache and body aches is consistent with a viral upper respiratory infection or influenza. No meningeal signs or red flags identified. Standard outpatient management appropriate."
                })
            else:
                return json.dumps({
                    "extracted_symptoms": ["unspecified symptoms"],
                    "severity_score": 3,
                    "is_emergency": False,
                    "red_flags": [],
                    "distress_level": "low",
                    "reasoning": "Symptoms do not match critical patterns. General physician evaluation recommended."
                })

        # ── Stage 3: Routing ── (checked BEFORE knowledge retrieval to avoid prompt collision)
        if "routing" in sys_lower or "router" in sys_lower or "decide" in sys_lower:
            if is_cardio:
                route, reason, conf = "EMERGENCY", "Severity score 9 with emergency flag. Acute chest pain with cardiac risk factors requires immediate emergency department evaluation and cardiology consultation.", 0.98
            elif is_neuro:
                route, reason, conf = "NEUROLOGY", "Sudden onset neurological symptoms (dizziness, visual disturbance) in elderly diabetic patient requires urgent neurology assessment to rule out cerebrovascular event.", 0.92
            elif is_pharm:
                route, reason, conf = "PHARMACY", "Drug-induced skin reaction requires pharmacy review for medication adjustment and alternative antibiotic selection.", 0.95
            elif is_gen:
                route, reason, conf = "GENERAL_PHYSICIAN", "Viral syndrome presentation with moderate severity. Standard primary care evaluation appropriate with return precautions.", 0.90
            else:
                route, reason, conf = "GENERAL_PHYSICIAN", "Default routing for unclassified symptoms.", 0.70

            return json.dumps({
                "target_agent": route,
                "reasoning": reason,
                "confidence": conf
            })

        # ── Stage 2: Knowledge Retrieval ──
        if "knowledge retrieval" in sys_lower or "clinical knowledge" in sys_lower or "guideline" in sys_lower:
            if is_cardio:
                return json.dumps({
                    "clinical_guidelines": [
                        "ACC/AHA Guidelines: Immediate 12-lead ECG within 10 minutes of presentation",
                        "STEMI Protocol: Door-to-balloon time target < 90 minutes",
                        "Administer aspirin 325mg chewable, nitroglycerin sublingual PRN",
                        "Serial troponin measurements at 0, 3, and 6 hours"
                    ],
                    "drug_interactions": [
                        "Nitroglycerin contraindicated with PDE5 inhibitors (sildenafil)",
                        "Beta-blockers may interact with calcium channel blockers"
                    ],
                    "specialist_recommendations": [
                        "Immediate cardiology consultation",
                        "Interventional cardiology on standby for potential PCI"
                    ],
                    "similar_cases": [
                        "Case #A1023: 58M with similar presentation → NSTEMI confirmed, PCI performed",
                        "Case #A0887: 52M chest pain → unstable angina, medical management"
                    ]
                })
            elif is_neuro:
                return json.dumps({
                    "clinical_guidelines": [
                        "AHA/ASA Stroke Guidelines: FAST assessment and NIH Stroke Scale scoring",
                        "CT/MRI brain imaging within 60 minutes for acute neurological symptoms",
                        "Blood glucose check - hypoglycemia can mimic stroke symptoms",
                        "Vestibular assessment: Dix-Hallpike and HINTS exam"
                    ],
                    "drug_interactions": [
                        "Metformin: ensure renal function before contrast imaging",
                        "Anticoagulants require careful dosing with renal impairment"
                    ],
                    "specialist_recommendations": [
                        "Urgent neurology consultation",
                        "Consider neuro-ophthalmology if visual symptoms persist"
                    ],
                    "similar_cases": [
                        "Case #N0445: 65F diabetic with dizziness → vertebrobasilar insufficiency",
                        "Case #N0312: 60M sudden vertigo → benign paroxysmal positional vertigo"
                    ]
                })
            elif is_pharm:
                return json.dumps({
                    "clinical_guidelines": [
                        "Drug Allergy Assessment: Classify reaction severity (mild/moderate/severe)",
                        "Document allergy in patient record with cross-reactivity notes",
                        "Penicillin allergy cross-reactivity rate with cephalosporins: ~2%",
                        "Consider alternative antibiotics: azithromycin, fluoroquinolones"
                    ],
                    "drug_interactions": [
                        "Amoxicillin may reduce efficacy of oral contraceptives",
                        "Concurrent allopurinol increases rash risk with amoxicillin"
                    ],
                    "specialist_recommendations": [
                        "Pharmacy consultation for drug substitution",
                        "Consider allergist referral if recurrent drug reactions"
                    ],
                    "similar_cases": [
                        "Case #P0178: 32F amoxicillin rash → switched to azithromycin, resolved",
                        "Case #P0201: 40M penicillin allergy → successful cephalosporin challenge"
                    ]
                })
            else:
                return json.dumps({
                    "clinical_guidelines": [
                        "Supportive care: rest, hydration, antipyretics (acetaminophen/ibuprofen)",
                        "Return precautions: worsening fever >103°F, neck stiffness, rash",
                        "Consider influenza testing if within 48-hour symptom window",
                        "COVID-19/RSV testing per current CDC guidelines"
                    ],
                    "drug_interactions": [
                        "NSAIDs: avoid with renal impairment or GI bleeding history",
                        "Acetaminophen: max 4g/day, reduce with hepatic disease"
                    ],
                    "specialist_recommendations": [
                        "Primary care follow-up if symptoms persist beyond 7 days",
                        "ID consultation if fever persists >5 days without clear source"
                    ],
                    "similar_cases": [
                        "Case #G0567: 25F viral syndrome → resolved with supportive care in 5 days",
                        "Case #G0489: 30M fever/headache → influenza A positive, oseltamivir prescribed"
                    ]
                })

        # (Routing detection was moved above knowledge retrieval to avoid prompt collision)

        # ── Stage 3b: Specialist Analysis ──
        if "specialist" in sys_lower or "physician" in sys_lower or "cardiology" in sys_lower or "neurology" in sys_lower or "pharmacy" in sys_lower:
            if is_cardio or "cardiology" in sys_lower:
                return json.dumps({
                    "specialist_type": "CARDIOLOGY",
                    "findings": [
                        "Presentation consistent with acute coronary syndrome",
                        "Risk stratification: HIGH (age >50, hypertension, acute onset)",
                        "TIMI risk score estimated 4-5 (intermediate-high risk)",
                        "Differential includes NSTEMI, unstable angina, aortic dissection"
                    ],
                    "recommended_tests": [
                        "12-lead ECG (STAT)",
                        "Serial Troponin I/T at 0h, 3h, 6h",
                        "Chest X-ray (portable)",
                        "Complete metabolic panel and CBC",
                        "BNP/NT-proBNP",
                        "Echocardiogram if hemodynamically unstable"
                    ],
                    "treatment_suggestions": [
                        "Aspirin 325mg chewable immediately",
                        "Nitroglycerin 0.4mg sublingual PRN chest pain",
                        "IV access and continuous cardiac monitoring",
                        "Morphine 2-4mg IV for refractory pain",
                        "Prepare for potential cardiac catheterization"
                    ],
                    "urgency_notes": "CRITICAL: Activate cardiac catheterization lab if STEMI pattern on ECG. Time-sensitive - every minute of delay increases myocardial damage."
                })
            elif is_neuro or "neurology" in sys_lower:
                return json.dumps({
                    "specialist_type": "NEUROLOGY",
                    "findings": [
                        "Acute vestibular syndrome with visual component",
                        "Diabetic neuropathy cannot be excluded",
                        "HINTS exam recommended to differentiate central vs peripheral cause",
                        "Posterior circulation stroke must be ruled out given sudden onset"
                    ],
                    "recommended_tests": [
                        "CT Head without contrast (STAT)",
                        "MRI Brain with DWI sequences",
                        "CT Angiography of head and neck",
                        "Blood glucose and HbA1c",
                        "Complete blood count, BMP, coagulation studies",
                        "Vestibular function testing"
                    ],
                    "treatment_suggestions": [
                        "IV access and continuous monitoring",
                        "Blood glucose management per diabetic protocol",
                        "Meclizine 25mg for symptomatic vertigo relief",
                        "Fall precautions and bed rest",
                        "Antiplatelet therapy if stroke confirmed"
                    ],
                    "urgency_notes": "URGENT: Rule out posterior circulation stroke within 4.5-hour window for thrombolytic eligibility. Maintain NPO status until swallow assessment complete."
                })
            elif is_pharm or "pharmacy" in sys_lower:
                return json.dumps({
                    "specialist_type": "PHARMACY",
                    "findings": [
                        "Type IV delayed hypersensitivity reaction to Amoxicillin",
                        "No signs of anaphylaxis or angioedema",
                        "Maculopapular rash distribution on bilateral upper extremities",
                        "Cross-reactivity risk with other beta-lactams: ~2%"
                    ],
                    "recommended_tests": [
                        "Skin prick testing for penicillin allergy confirmation",
                        "Complete blood count with differential (check eosinophilia)",
                        "IgE levels if severe allergic reaction suspected",
                        "Document allergy in medical records system"
                    ],
                    "treatment_suggestions": [
                        "Discontinue Amoxicillin immediately",
                        "Switch to Azithromycin 500mg Day 1, then 250mg Days 2-5",
                        "Cetirizine 10mg daily for pruritus",
                        "Topical hydrocortisone 1% cream for rash areas",
                        "Monitor for 24-48 hours for resolution"
                    ],
                    "urgency_notes": "LOW URGENCY: Mild drug reaction. Discontinue offending agent and substitute. Educate patient on penicillin allergy documentation. Follow-up in 1 week."
                })
            else:
                return json.dumps({
                    "specialist_type": "GENERAL_PHYSICIAN",
                    "findings": [
                        "Viral upper respiratory infection most likely diagnosis",
                        "Duration of 3 days consistent with typical viral course",
                        "No focal infection source identified",
                        "Adequate hydration and nutrition status"
                    ],
                    "recommended_tests": [
                        "Rapid influenza test (if within 48h onset)",
                        "COVID-19 rapid antigen test",
                        "Complete blood count if fever persists >5 days",
                        "Urinalysis to rule out UTI as fever source"
                    ],
                    "treatment_suggestions": [
                        "Acetaminophen 650mg every 6 hours for fever/pain",
                        "Oral hydration: minimum 2L/day clear fluids",
                        "Rest and isolation until afebrile for 24 hours",
                        "Oseltamivir if influenza positive and within 48h window",
                        "Return precautions education provided"
                    ],
                    "urgency_notes": "ROUTINE: Standard viral illness management. Follow up if fever exceeds 103°F, new neck stiffness, photophobia, or persistent symptoms beyond 7 days."
                })

        # ── Stage 4: Care Coordination ──
        if "coordination" in sys_lower or "care plan" in sys_lower or "final" in sys_lower:
            return json.dumps({
                "triage_summary": "Triage assessment complete. Care plan generated based on multi-agent clinical analysis.",
                "follow_up_instructions": ["Follow up with assigned specialist within recommended timeframe"],
                "diagnostic_tests": ["As recommended by specialist"],
                "treatment_plan": ["Follow specialist treatment protocol"]
            })

        return json.dumps({"response": "No specific handler matched. Please refine your query."})


def get_llm_adapter(provider: str, model_name: str) -> BaseLLMAdapter:
    """Factory function to create the appropriate LLM adapter.
    
    Supports: mock, openai, anthropic, gemini, ollama, azure, bedrock, and any LiteLLM-supported provider.
    """
    if provider.lower() == "mock":
        return MockLLMAdapter()
    return LiteLLMAdapter(model_name=model_name)
