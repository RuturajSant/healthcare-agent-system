import json
import re
from app.models.schemas import PatientIntake, SymptomUnderstanding
from app.core.llm_provider import BaseLLMAdapter

class SymptomExtractionAgent:
    def __init__(self, llm: BaseLLMAdapter):
        self.llm = llm

    async def run(self, intake: PatientIntake) -> SymptomUnderstanding:
        system_prompt = (
            "You are a clinical triage nurse expert in symptom extraction. "
            "Extract the symptoms, score the severity (1-10), flag if it is an emergency, "
            "identify red flags, distress level, and reasoning. "
            "Return ONLY a valid JSON object matching this schema: "
            "{'extracted_symptoms': [], 'severity_score': int, 'is_emergency': bool, "
            "'red_flags': [], 'distress_level': str, 'reasoning': str}"
        )
        user_prompt = f"Patient says: {intake.symptom_description}. History: {intake.medical_history}"
        
        response = await self.llm.generate(system_prompt, user_prompt)
        
        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            # Fallback regex extraction (simple approximation for robustness)
            severity = 5
            match = re.search(r'"severity_score"\s*:\s*(\d+)', response)
            if match:
                severity = int(match.group(1))
            is_emergency = 'true' in response.lower()
            data = {
                "extracted_symptoms": [intake.symptom_description],
                "severity_score": severity,
                "is_emergency": is_emergency,
                "red_flags": [],
                "distress_level": "Unknown",
                "reasoning": "Regex fallback used due to invalid JSON."
            }
            
        return SymptomUnderstanding(**data)
