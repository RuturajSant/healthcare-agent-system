import json
from app.models.schemas import SymptomUnderstanding, KnowledgeRetrievalResult, RoutingDecision, SpecialistRoute
from app.core.llm_provider import BaseLLMAdapter

class ClinicalRouterAgent:
    def __init__(self, llm: BaseLLMAdapter):
        self.llm = llm

    async def run(self, symptoms: SymptomUnderstanding, knowledge: KnowledgeRetrievalResult) -> RoutingDecision:
        system_prompt = (
            "You are a clinical routing agent. Based on symptoms and retrieved knowledge, "
            "decide the best specialist route: EMERGENCY, GENERAL_PHYSICIAN, PHARMACY, NEUROLOGY, CARDIOLOGY. "
            "Return ONLY a valid JSON object matching this schema: "
            "{'target_agent': 'ROUTE', 'reasoning': 'str', 'confidence': float}"
        )
        user_prompt = f"Symptoms: {symptoms.extracted_symptoms}\nSeverity: {symptoms.severity_score}"
        
        response = await self.llm.generate(system_prompt, user_prompt)
        
        try:
            data = json.loads(response)
            # Ensure valid enum
            if data.get('target_agent') not in [e.value for e in SpecialistRoute]:
                data['target_agent'] = "GENERAL_PHYSICIAN"
        except json.JSONDecodeError:
            data = {
                "target_agent": "GENERAL_PHYSICIAN",
                "reasoning": "Fallback routing.",
                "confidence": 0.5
            }
            
        return RoutingDecision(**data)
