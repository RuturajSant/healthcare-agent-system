from app.models.schemas import PatientIntake, CarePlanOutput, SpecialistRoute
from app.agents.symptom_agent import SymptomExtractionAgent
from app.agents.retrieval_agent import KnowledgeRetrievalAgent
from app.agents.routing_agent import ClinicalRouterAgent
from app.agents.specialist_agents import get_specialist_agent
from app.agents.care_coordination_agent import CareCoordinationAgent
from app.core.llm_provider import get_llm_adapter
from app.core.config import get_settings


class TriageWorkflow:
    """Orchestrates the full 4-stage multi-agent clinical triage pipeline.
    
    Stage 1: Symptom Extraction
    Stage 2: Knowledge Retrieval (skipped on emergency)
    Stage 3: Clinical Routing + Specialist Analysis (skipped on emergency)
    Stage 4: Care Coordination
    """

    def __init__(self):
        settings = get_settings()
        self.llm = get_llm_adapter(settings.LLM_PROVIDER, settings.MODEL_NAME)

        self.symptom_agent = SymptomExtractionAgent(self.llm)
        self.retrieval_agent = KnowledgeRetrievalAgent(self.llm)
        self.routing_agent = ClinicalRouterAgent(self.llm)
        self.coordination_agent = CareCoordinationAgent()

    async def run(self, intake: PatientIntake) -> CarePlanOutput:
        agent_trace = []

        # ── Stage 1: Symptom Extraction ──
        symptoms = await self.symptom_agent.run(intake)
        agent_trace.append({
            "agent": "SymptomExtraction",
            "stage": 1,
            "status": "completed",
            "result": symptoms.model_dump(),
        })

        # ── Emergency Early Termination ──
        if symptoms.severity_score >= 8 or symptoms.is_emergency:
            # Add placeholder trace entries for skipped stages
            agent_trace.append({
                "agent": "KnowledgeRetrieval",
                "stage": 2,
                "status": "skipped",
                "result": {"reason": "Emergency protocol - bypassed for immediate care coordination"},
            })
            agent_trace.append({
                "agent": "ClinicalRouter",
                "stage": 3,
                "status": "skipped",
                "result": {"target_agent": "EMERGENCY", "reasoning": "Emergency bypass - direct escalation"},
            })
            agent_trace.append({
                "agent": "SpecialistAnalysis",
                "stage": 3,
                "status": "skipped",
                "result": {"reason": "Emergency protocol - specialist consulted in ED"},
            })
            agent_trace.append({
                "agent": "CareCoordination",
                "stage": 4,
                "status": "completed",
                "result": {"mode": "emergency_protocol"},
            })

            care_plan = await self.coordination_agent.run(
                intake, symptoms, None, None, agent_trace
            )
            return care_plan

        # ── Stage 2: Knowledge Retrieval ──
        knowledge = await self.retrieval_agent.run(symptoms, intake)
        agent_trace.append({
            "agent": "KnowledgeRetrieval",
            "stage": 2,
            "status": "completed",
            "result": knowledge.model_dump(),
        })

        # ── Stage 3a: Clinical Routing ──
        routing = await self.routing_agent.run(symptoms, knowledge)
        agent_trace.append({
            "agent": "ClinicalRouter",
            "stage": 3,
            "status": "completed",
            "result": {
                "target_agent": routing.target_agent.value,
                "reasoning": routing.reasoning,
                "confidence": routing.confidence,
            },
        })

        # ── Stage 3b: Specialist Analysis ──
        specialist_agent = get_specialist_agent(routing.target_agent, self.llm)
        specialist_analysis = await specialist_agent.run(symptoms)
        agent_trace.append({
            "agent": "SpecialistAnalysis",
            "stage": 3,
            "status": "completed",
            "result": specialist_analysis.model_dump(),
        })

        # ── Stage 4: Care Coordination ──
        care_plan = await self.coordination_agent.run(
            intake, symptoms, routing, specialist_analysis, agent_trace
        )

        # Add final care coordination trace
        agent_trace.append({
            "agent": "CareCoordination",
            "stage": 4,
            "status": "completed",
            "result": {
                "triage_summary": care_plan.triage_summary[:100] + "...",
                "is_emergency": care_plan.is_emergency,
                "recommended_specialist": care_plan.recommended_specialist,
            },
        })
        care_plan.agent_trace = agent_trace

        return care_plan
