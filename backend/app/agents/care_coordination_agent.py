from app.models.schemas import (
    CarePlanOutput, PatientIntake, SymptomUnderstanding,
    SpecialistAnalysis, RoutingDecision
)
from typing import List, Optional


class CareCoordinationAgent:
    """Stage 4: Aggregates all previous agent outputs into a comprehensive CarePlanOutput."""

    async def run(
        self,
        intake: PatientIntake,
        symptoms: SymptomUnderstanding,
        routing: Optional[RoutingDecision],
        specialist_analysis: Optional[SpecialistAnalysis],
        agent_trace: List[dict],
    ) -> CarePlanOutput:

        is_emergency = symptoms.severity_score >= 8 or symptoms.is_emergency

        if is_emergency:
            specialist_name = "EMERGENCY"
            if routing:
                specialist_name = routing.target_agent.value if hasattr(routing.target_agent, 'value') else str(routing.target_agent)
            
            summary = (
                f"EMERGENCY PROTOCOL ACTIVATED. Patient {intake.name} (age {intake.age}) presents with "
                f"critical symptoms: {', '.join(symptoms.extracted_symptoms)}. "
                f"Severity: {symptoms.severity_score}/10. "
                f"Red flags identified: {', '.join(symptoms.red_flags)}. "
                f"Immediate emergency department evaluation required."
            )

            return CarePlanOutput(
                patient_id=intake.patient_id,
                triage_summary=summary,
                severity_score=symptoms.severity_score,
                is_emergency=True,
                recommended_specialist=specialist_name,
                follow_up_instructions=[
                    "Present to nearest emergency department immediately",
                    "Call 911 if symptoms worsen during transit",
                    "Do not drive yourself - have someone drive or call ambulance",
                    "Bring current medication list and insurance information",
                    "Do not eat or drink anything until evaluated",
                ],
                diagnostic_tests=(
                    specialist_analysis.recommended_tests if specialist_analysis
                    else ["12-lead ECG", "Cardiac biomarkers", "Chest X-ray", "Complete blood panel"]
                ),
                treatment_plan=(
                    specialist_analysis.treatment_suggestions if specialist_analysis
                    else ["Immediate emergency stabilization", "IV access and monitoring", "Specialist consultation STAT"]
                ),
                emergency_alert_triggered=True,
                agent_trace=agent_trace,
            )

        # Non-emergency care plan
        specialist_name = "GENERAL_PHYSICIAN"
        if routing:
            specialist_name = routing.target_agent.value if hasattr(routing.target_agent, 'value') else str(routing.target_agent)

        findings_text = ""
        if specialist_analysis and specialist_analysis.findings:
            findings_text = "; ".join(specialist_analysis.findings)

        summary = (
            f"Patient {intake.name} (age {intake.age}) presents with: "
            f"{', '.join(symptoms.extracted_symptoms)}. "
            f"Severity: {symptoms.severity_score}/10 ({symptoms.distress_level} distress). "
            f"Routed to {specialist_name} with {routing.confidence:.0%} confidence. "
            f"Assessment: {findings_text if findings_text else symptoms.reasoning}"
        )

        follow_ups = []
        if specialist_analysis and specialist_analysis.urgency_notes:
            follow_ups.append(specialist_analysis.urgency_notes)
        follow_ups.extend([
            f"Schedule follow-up appointment with {specialist_name} within recommended timeframe",
            "Return to emergency department if symptoms significantly worsen",
            "Keep a symptom diary noting any changes in frequency or severity",
            "Ensure all prescribed medications are taken as directed",
        ])

        return CarePlanOutput(
            patient_id=intake.patient_id,
            triage_summary=summary,
            severity_score=symptoms.severity_score,
            is_emergency=False,
            recommended_specialist=specialist_name,
            follow_up_instructions=follow_ups,
            diagnostic_tests=specialist_analysis.recommended_tests if specialist_analysis else [],
            treatment_plan=specialist_analysis.treatment_suggestions if specialist_analysis else [],
            emergency_alert_triggered=False,
            agent_trace=agent_trace,
        )
