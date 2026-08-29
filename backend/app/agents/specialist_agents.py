import json
from app.models.schemas import SymptomUnderstanding, SpecialistRoute, SpecialistAnalysis
from app.core.llm_provider import BaseLLMAdapter


class BaseSpecialistAgent:
    """Base class for all specialist agents."""

    def __init__(self, llm: BaseLLMAdapter, route: SpecialistRoute):
        self.llm = llm
        self.route = route

    async def run(self, symptoms: SymptomUnderstanding) -> SpecialistAnalysis:
        system_prompt = (
            f"You are a {self.route.value} specialist AI consultant. "
            "Analyze the patient's symptoms and provide your clinical assessment. "
            "Return ONLY a valid JSON object with these exact fields:\n"
            '{"specialist_type": "SPECIALTY_NAME", "findings": ["finding1", "finding2"], '
            '"recommended_tests": ["test1", "test2"], "treatment_suggestions": ["treatment1", "treatment2"], '
            '"urgency_notes": "urgency description"}'
        )
        user_prompt = (
            f"Symptoms: {', '.join(symptoms.extracted_symptoms)}\n"
            f"Severity Score: {symptoms.severity_score}/10\n"
            f"Red Flags: {', '.join(symptoms.red_flags) if symptoms.red_flags else 'None'}\n"
            f"Distress Level: {symptoms.distress_level}\n"
            f"Clinical Reasoning: {symptoms.reasoning}"
        )

        response = await self.llm.generate(system_prompt, user_prompt)

        try:
            data = json.loads(response)
            # Ensure findings is a list
            if isinstance(data.get("findings"), str):
                data["findings"] = [data["findings"]]
            data["specialist_type"] = self.route.value
        except (json.JSONDecodeError, TypeError):
            data = {
                "specialist_type": self.route.value,
                "findings": ["Unable to generate specific findings from LLM response"],
                "recommended_tests": ["Standard diagnostic panel recommended"],
                "treatment_suggestions": ["Follow standard protocol for presenting symptoms"],
                "urgency_notes": "Standard care timeline advised. Consult attending physician.",
            }

        return SpecialistAnalysis(**data)


class GeneralPhysicianAgent(BaseSpecialistAgent):
    def __init__(self, llm: BaseLLMAdapter):
        super().__init__(llm, SpecialistRoute.GENERAL_PHYSICIAN)


class PharmacyReviewAgent(BaseSpecialistAgent):
    def __init__(self, llm: BaseLLMAdapter):
        super().__init__(llm, SpecialistRoute.PHARMACY)


class NeuroSpecialistAgent(BaseSpecialistAgent):
    def __init__(self, llm: BaseLLMAdapter):
        super().__init__(llm, SpecialistRoute.NEUROLOGY)


class CardiologyAgent(BaseSpecialistAgent):
    def __init__(self, llm: BaseLLMAdapter):
        super().__init__(llm, SpecialistRoute.CARDIOLOGY)


def get_specialist_agent(route: SpecialistRoute, llm: BaseLLMAdapter) -> BaseSpecialistAgent:
    """Factory to return the correct specialist agent based on routing decision."""
    mapping = {
        SpecialistRoute.CARDIOLOGY: CardiologyAgent,
        SpecialistRoute.NEUROLOGY: NeuroSpecialistAgent,
        SpecialistRoute.PHARMACY: PharmacyReviewAgent,
        SpecialistRoute.GENERAL_PHYSICIAN: GeneralPhysicianAgent,
        SpecialistRoute.EMERGENCY: CardiologyAgent,  # Emergency defaults to cardiology
    }
    agent_class = mapping.get(route, GeneralPhysicianAgent)
    return agent_class(llm)
