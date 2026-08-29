import json
import os
from app.models.schemas import PatientIntake, SymptomUnderstanding, KnowledgeRetrievalResult
from app.core.llm_provider import BaseLLMAdapter

class KnowledgeRetrievalAgent:
    def __init__(self, llm: BaseLLMAdapter):
        self.llm = llm
        self.knowledge_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'medical_knowledge.json')

    async def run(self, symptoms: SymptomUnderstanding, intake: PatientIntake) -> KnowledgeRetrievalResult:
        # Load knowledge base
        kb_content = ""
        if os.path.exists(self.knowledge_file):
            with open(self.knowledge_file, 'r') as f:
                kb_content = f.read()

        system_prompt = (
            "You are a clinical knowledge retrieval expert. "
            "Given the patient's symptoms and a clinical knowledge base, return relevant guidelines, "
            "drug interactions, specialist recommendations, and similar cases. "
            "Return ONLY a valid JSON object matching this schema: "
            "{'clinical_guidelines': [], 'drug_interactions': [], 'specialist_recommendations': [], 'similar_cases': []}"
        )
        user_prompt = f"Symptoms: {symptoms.extracted_symptoms}\nKnowledge Base Snippet: {kb_content[:1000]}"
        
        response = await self.llm.generate(system_prompt, user_prompt)
        
        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            data = {
                "clinical_guidelines": [],
                "drug_interactions": [],
                "specialist_recommendations": [],
                "similar_cases": []
            }
            
        return KnowledgeRetrievalResult(**data)
