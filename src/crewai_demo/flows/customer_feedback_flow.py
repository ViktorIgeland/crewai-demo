#!/usr/bin/env python
"""
Customer Feedback Analysis Flow

This flow orchestrates multiple crews to:
1. Analyze customer feedback sentiment and extract feature requests
2. Route based on urgency (critical issues get immediate escalation)
3. Run parallel assessments (technical feasibility AND business impact)
4. Prioritize features using RICE framework
5. Create Trello cards and send Slack notifications

Demonstrates CrewAI Flow features:
- @start() - Entry point
- @listen() - Sequential execution
- @router() - Conditional routing based on urgency
- or_() - Continue when ANY of multiple paths complete
- and_() - Wait for ALL parallel processes to complete

Usage:
    uv run feedback_flow
    uv run feedback_flow_plot
"""
from typing import Optional

from pydantic import BaseModel, Field

from crewai.flow import Flow, and_, listen, or_, router, start

from crewai_demo.crews.feedback_analysis_crew import FeedbackAnalysisCrew
from crewai_demo.crews.output_crew import OutputCrew
from crewai_demo.crews.prioritization_crew import PrioritizationCrew
from crewai_demo.flows.sample_feedback import SAMPLE_FEEDBACK
from crewai_demo.models import (
    CriticalEscalationOutput,
    CriticalIssueAlert,
    FeatureExtractionOutput,
    PrioritizationOutput,
    SlackNotificationOutput,
    TrelloCardsOutput,
    TrelloCardsToCreateOutput,
)
from crewai_demo.tools.slack_tool import SlackNotifyTool
from crewai_demo.tools.trello_tool import create_trello_cards_batch


class CustomerFeedbackState(BaseModel):
    """State management for the Customer Feedback Flow."""
    
    # Input
    raw_feedback: list[str] = Field(default_factory=list)
    
    # After analysis crew (structured output)
    extracted_features: Optional[FeatureExtractionOutput] = None
    extracted_features_json: str = ""  # JSON serialized for passing to next crew
    
    # Routing state (for conditional flow demo)
    has_critical_issues: bool = False
    critical_keywords_found: list[str] = Field(default_factory=list)
    escalation_output: Optional[CriticalEscalationOutput] = None
    
    # Parallel assessment results (for and_ demo)
    technical_feasibility_score: Optional[float] = None
    business_impact_score: Optional[float] = None
    combined_assessment_complete: bool = False
    
    # After prioritization crew (structured output)
    prioritized_features: Optional[PrioritizationOutput] = None
    prioritized_features_json: str = ""  # JSON serialized for passing to next crew
    
    # After output crew (structured output)
    trello_cards_to_create: Optional[TrelloCardsToCreateOutput] = None
    trello_cards: Optional[TrelloCardsOutput] = None
    slack_notification: Optional[SlackNotificationOutput] = None
    
    # Metadata
    feedback_count: int = 0
    flow_path: str = ""  # Track which path the flow took


class CustomerFeedbackFlow(Flow[CustomerFeedbackState]):
    """
    A flow that processes customer feedback through multiple AI crews:
    
    1. Feedback Analysis Crew: Analyzes sentiment and extracts features
    2. Router: Checks for critical issues
       - URGENT path: Immediate Slack escalation
       - NORMAL path: Standard prioritization
    3. Parallel Assessments: Technical feasibility AND Business impact
    4. Prioritization Crew: Scores and ranks features using RICE
    5. Output Crew: Creates Trello cards and sends Slack notifications
    
    The flow demonstrates:
    - @router() for conditional branching based on urgency
    - or_() to continue when either urgent OR normal path completes
    - and_() to wait for BOTH parallel assessments
    - Multi-crew orchestration with state passing
    - Third-party integrations (Trello, Slack)
    """

    # =========================================================================
    # STAGE 1: Load and Analyze Feedback
    # =========================================================================

    @start()
    def load_feedback(self):
        """Load customer feedback data."""
        print("\n" + "="*60)
        print("📥 LOADING CUSTOMER FEEDBACK")
        print("="*60)
        
        # Use sample feedback if none provided
        if not self.state.raw_feedback:
            self.state.raw_feedback = SAMPLE_FEEDBACK
            print(f"Using {len(SAMPLE_FEEDBACK)} sample feedback entries")
        
        self.state.feedback_count = len(self.state.raw_feedback)
        
        print(f"\n📊 Loaded {self.state.feedback_count} feedback entries")
        for i, feedback in enumerate(self.state.raw_feedback[:3], 1):
            preview = feedback[:100] + "..." if len(feedback) > 100 else feedback
            print(f"   {i}. {preview}")
        if self.state.feedback_count > 3:
            print(f"   ... and {self.state.feedback_count - 3} more")
        
        return self.state.raw_feedback

    @listen(load_feedback)
    def analyze_feedback(self):
        """Run the Feedback Analysis Crew to analyze sentiment and extract features."""
        print("\n" + "="*60)
        print("🔍 CREW 1: FEEDBACK ANALYSIS")
        print("="*60)
        print("Agents: Sentiment Analyst, Feature Extractor")
        print("Tasks: Analyze sentiment, Extract feature requests")
        print("-"*60)
        
        # Prepare feedback text for the crew
        feedback_text = "\n\n---\n\n".join([
            f"Feedback #{i+1}:\n{feedback}" 
            for i, feedback in enumerate(self.state.raw_feedback)
        ])
        
        result = (
            FeedbackAnalysisCrew()
            .crew()
            .kickoff(inputs={"feedback_text": feedback_text})
        )
        
        # Store structured output if available, otherwise use raw
        if result.pydantic:
            self.state.extracted_features = result.pydantic
            self.state.extracted_features_json = result.pydantic.model_dump_json(indent=2)
            feature_count = len(result.pydantic.features)
            print(f"\n✅ Feedback analysis complete!")
            print(f"   Extracted {feature_count} features (structured output)")
        else:
            self.state.extracted_features_json = result.raw
            print("\n✅ Feedback analysis complete!")
            print(f"   Extracted features summary length: {len(result.raw)} chars")

    # =========================================================================
    # STAGE 2: Router - Check for Critical Issues
    # =========================================================================

    @router(analyze_feedback)
    def check_urgency(self):
        """
        Route based on whether critical issues were detected.
        
        This demonstrates @router() for conditional branching:
        - Returns "urgent" if critical keywords/issues found
        - Returns "normal" for standard processing
        """
        print("\n" + "="*60)
        print("🚦 ROUTER: CHECKING FOR CRITICAL ISSUES")
        print("="*60)
        
        # Check for critical keywords in raw feedback
        critical_keywords = [
            "urgent", "critical", "data loss", "security", "breach",
            "legal", "crash", "down", "outage", "emergency"
        ]
        
        found_keywords = []
        for feedback in self.state.raw_feedback:
            feedback_lower = feedback.lower()
            for keyword in critical_keywords:
                if keyword in feedback_lower and keyword not in found_keywords:
                    found_keywords.append(keyword)
        
        self.state.critical_keywords_found = found_keywords
        
        if found_keywords:
            self.state.has_critical_issues = True
            print(f"🚨 CRITICAL ISSUES DETECTED!")
            print(f"   Keywords found: {', '.join(found_keywords)}")
            print(f"   → Routing to URGENT path for immediate escalation")
            return "urgent"
        else:
            print(f"✅ No critical issues detected")
            print(f"   → Routing to NORMAL path for standard processing")
            return "normal"

    # =========================================================================
    # STAGE 3A: Urgent Path - Immediate Escalation
    # =========================================================================

    @listen("urgent")
    def escalate_critical_issues(self):
        """
        Immediate escalation for critical issues.
        
        This path is triggered when @router returns "urgent".
        Sends immediate Slack notification to alert the team.
        """
        print("\n" + "="*60)
        print("🚨 URGENT PATH: ESCALATING CRITICAL ISSUES")
        print("="*60)
        
        self.state.flow_path = "urgent"
        
        # Build critical issue alert
        alert = CriticalIssueAlert(
            issue_title="Critical Customer Issue Detected",
            severity="critical",
            affected_customers=50,  # From the sample feedback
            description=f"Critical issues detected in customer feedback. Keywords: {', '.join(self.state.critical_keywords_found)}",
            recommended_action="Immediate investigation required by engineering team",
            source_feedback_ids=[1]  # First feedback entry
        )
        
        # Send immediate Slack escalation
        slack_tool = SlackNotifyTool()
        escalation_message = f"""🚨 *CRITICAL ISSUE ESCALATION* 🚨

*Severity:* {alert.severity.upper()}
*Issue:* {alert.issue_title}
*Affected Customers:* ~{alert.affected_customers}

*Keywords Detected:* {', '.join(self.state.critical_keywords_found)}

*Description:*
{alert.description}

*Recommended Action:*
{alert.recommended_action}

_This is an automated escalation from the Customer Feedback Analysis Flow._
_Standard prioritization will continue in parallel._"""

        print(f"\n📤 Sending immediate Slack escalation...")
        result = slack_tool._run(escalation_message)
        print(f"   {result}")
        
        # Store escalation output
        self.state.escalation_output = CriticalEscalationOutput(
            alerts=[alert],
            escalation_sent=True,
            escalation_channel="slack",
            summary=f"Escalated {len([alert])} critical issue(s) to Slack"
        )
        
        print(f"\n✅ Critical issue escalation complete!")
        return "escalation_complete"

    # =========================================================================
    # STAGE 3B: Normal Path - Standard Processing
    # =========================================================================

    @listen("normal")
    def proceed_to_assessment(self):
        """
        Normal path when no critical issues are found.
        Simply marks the path and continues to parallel assessments.
        """
        print("\n" + "="*60)
        print("✅ NORMAL PATH: PROCEEDING TO ASSESSMENT")
        print("="*60)
        
        self.state.flow_path = "normal"
        print("No critical issues - continuing with standard prioritization flow")
        return "assessment_ready"

    # =========================================================================
    # STAGE 4: Parallel Assessments (demonstrates and_)
    # =========================================================================

    @listen(or_(escalate_critical_issues, proceed_to_assessment))
    def assess_technical_feasibility(self):
        """
        Assess technical feasibility of extracted features.
        
        This runs in PARALLEL with assess_business_impact.
        The or_() decorator means this triggers after EITHER:
        - escalate_critical_issues completes (urgent path)
        - proceed_to_assessment completes (normal path)
        """
        print("\n" + "="*60)
        print("🔧 PARALLEL ASSESSMENT 1: TECHNICAL FEASIBILITY")
        print("="*60)
        
        # Simulate technical assessment scoring
        # In a real implementation, this could be another crew
        feature_count = 0
        if self.state.extracted_features:
            feature_count = len(self.state.extracted_features.features)
        
        # Calculate a mock feasibility score based on feature complexity
        base_score = 7.5
        complexity_penalty = min(feature_count * 0.3, 2.0)
        self.state.technical_feasibility_score = round(base_score - complexity_penalty, 1)
        
        print(f"   Features to assess: {feature_count}")
        print(f"   Technical Feasibility Score: {self.state.technical_feasibility_score}/10")
        print(f"\n✅ Technical assessment complete!")
        
        return self.state.technical_feasibility_score

    @listen(or_(escalate_critical_issues, proceed_to_assessment))
    def assess_business_impact(self):
        """
        Assess business impact of extracted features.
        
        This runs in PARALLEL with assess_technical_feasibility.
        The or_() decorator means this triggers after EITHER:
        - escalate_critical_issues completes (urgent path)
        - proceed_to_assessment completes (normal path)
        """
        print("\n" + "="*60)
        print("📈 PARALLEL ASSESSMENT 2: BUSINESS IMPACT")
        print("="*60)
        
        # Simulate business impact scoring
        # In a real implementation, this could be another crew
        feature_count = 0
        if self.state.extracted_features:
            feature_count = len(self.state.extracted_features.features)
        
        # Calculate a mock impact score based on features and urgency
        base_score = 8.0
        urgency_bonus = 1.5 if self.state.has_critical_issues else 0
        self.state.business_impact_score = min(round(base_score + urgency_bonus, 1), 10.0)
        
        print(f"   Features to assess: {feature_count}")
        print(f"   Has critical issues: {self.state.has_critical_issues}")
        print(f"   Business Impact Score: {self.state.business_impact_score}/10")
        print(f"\n✅ Business impact assessment complete!")
        
        return self.state.business_impact_score

    # =========================================================================
    # STAGE 5: Combine Parallel Results (demonstrates and_)
    # =========================================================================

    @listen(and_(assess_technical_feasibility, assess_business_impact))
    def combine_assessments(self):
        """
        Combine results from both parallel assessments.
        
        This demonstrates and_() - it ONLY triggers after BOTH:
        - assess_technical_feasibility completes
        - assess_business_impact completes
        
        This ensures we have both scores before continuing.
        """
        print("\n" + "="*60)
        print("🔗 COMBINING PARALLEL ASSESSMENT RESULTS (and_)")
        print("="*60)
        
        self.state.combined_assessment_complete = True
        
        # Calculate combined priority multiplier
        tech_score = self.state.technical_feasibility_score or 5.0
        impact_score = self.state.business_impact_score or 5.0
        combined_score = (tech_score + impact_score) / 2
        
        print(f"   Technical Feasibility: {tech_score}/10")
        print(f"   Business Impact: {impact_score}/10")
        print(f"   Combined Assessment Score: {combined_score}/10")
        print(f"\n✅ Both parallel assessments complete - ready for prioritization!")
        
        return combined_score

    # =========================================================================
    # STAGE 6: Prioritization
    # =========================================================================

    @listen(combine_assessments)
    def prioritize_features(self):
        """Run the Prioritization Crew to score and rank features."""
        print("\n" + "="*60)
        print("📊 CREW 2: PRIORITIZATION (with planning enabled)")
        print("="*60)
        print("Agents: Technical Estimator, Product Manager")
        print("Tasks: Estimate effort, Prioritize using RICE framework")
        print(f"Context: Technical={self.state.technical_feasibility_score}, Impact={self.state.business_impact_score}")
        print("-"*60)
        
        result = (
            PrioritizationCrew()
            .crew()
            .kickoff(inputs={"extracted_features": self.state.extracted_features_json})
        )
        
        # Store structured output if available, otherwise use raw
        if result.pydantic:
            self.state.prioritized_features = result.pydantic
            self.state.prioritized_features_json = result.pydantic.model_dump_json(indent=2)
            feature_count = len(result.pydantic.prioritized_features)
            quick_wins = len(result.pydantic.quick_wins)
            print(f"\n✅ Prioritization complete!")
            print(f"   Prioritized {feature_count} features, {quick_wins} quick wins identified")
        else:
            self.state.prioritized_features_json = result.raw
            print("\n✅ Prioritization complete!")

    # =========================================================================
    # STAGE 7: Generate Card Definitions
    # =========================================================================

    @listen(prioritize_features)
    def generate_card_definitions(self):
        """Generate Trello card definitions from prioritized features."""
        print("\n" + "="*60)
        print("📝 GENERATING TRELLO CARD DEFINITIONS")
        print("="*60)
        print("Agent: Backlog Task Creator")
        print("Task: Transform prioritized features into card definitions")
        print("-"*60)
        
        from crewai import Crew, Process
        from crewai_demo.crews.output_crew import OutputCrew as OutputCrewClass
        
        # Create a crew with just the card definition task
        crew_instance = OutputCrewClass()
        task_creator_agent = crew_instance.task_creator()
        card_task = crew_instance.create_trello_cards()
        
        card_crew = Crew(
            agents=[task_creator_agent],
            tasks=[card_task],
            process=Process.sequential,
            verbose=True,
        )
        
        result = card_crew.kickoff(inputs={
            "prioritized_features": self.state.prioritized_features_json,
            "feedback_count": self.state.feedback_count,
        })
        
        if result.pydantic:
            self.state.trello_cards_to_create = result.pydantic
            print(f"\n✅ Card definitions generated: {len(result.pydantic.cards)} cards")
        else:
            print("\n⚠️ Could not parse card definitions")

    # =========================================================================
    # STAGE 8: Create Trello Cards
    # =========================================================================

    @listen(generate_card_definitions)
    def create_trello_cards_step(self):
        """Create all Trello cards programmatically from the generated definitions."""
        print("\n" + "="*60)
        print("📋 CREATING TRELLO CARDS")
        print("="*60)
        
        if not self.state.trello_cards_to_create:
            print("⚠️  No card definitions found - skipping Trello creation")
            return
        
        # Use the batch creation utility to create all cards
        self.state.trello_cards = create_trello_cards_batch(self.state.trello_cards_to_create)
        
        print(f"\n✅ Trello card creation complete!")
        print(f"   Created: {self.state.trello_cards.total_created}")
        if self.state.trello_cards.total_failed > 0:
            print(f"   Failed: {self.state.trello_cards.total_failed}")

    # =========================================================================
    # STAGE 9: Send Slack Notification
    # =========================================================================

    @listen(create_trello_cards_step)
    def send_slack_notification(self):
        """Send Slack summary after Trello cards have been created."""
        print("\n" + "="*60)
        print("💬 SENDING SLACK NOTIFICATION")
        print("="*60)
        print("Agent: Team Communication Specialist")
        print("Task: Send summary with actual Trello card results")
        print("-"*60)
        
        from crewai import Crew, Process, Task
        from crewai_demo.crews.output_crew import OutputCrew as OutputCrewClass
        
        # Build context with actual Trello results
        trello_summary = "No cards created"
        if self.state.trello_cards:
            trello_summary = f"{self.state.trello_cards.total_created} cards created successfully"
            if self.state.trello_cards.total_failed > 0:
                trello_summary += f", {self.state.trello_cards.total_failed} failed"
        
        # Reuse the team_communicator agent from OutputCrew
        crew_instance = OutputCrewClass()
        communicator = crew_instance.team_communicator()
        
        # Build top features summary for the agent
        top_features_text = ""
        if self.state.prioritized_features:
            for i, feature in enumerate(self.state.prioritized_features.prioritized_features[:3], 1):
                top_features_text += f"   {i}. {feature.name} ({feature.priority_tier}) - {feature.description[:100]}\n"
        
        quick_wins_text = ', '.join(self.state.prioritized_features.quick_wins) if self.state.prioritized_features and self.state.prioritized_features.quick_wins else 'None identified'
        
        slack_task = Task(
            description=f"""Send ONE summary message to Slack using the slack_notify tool.
            
IMPORTANT: Call the slack_notify tool exactly ONCE with the complete message. After you receive 
confirmation that the message was sent, your task is COMPLETE.

Create a HUMAN-READABLE message (NOT JSON) with these details:
• Feedback entries analyzed: {self.state.feedback_count}
• Features prioritized: {len(self.state.prioritized_features.prioritized_features) if self.state.prioritized_features else 0}
• Trello results: {trello_summary}
• Quick wins: {quick_wins_text}

Top 3 priority features:
{top_features_text if top_features_text else '   No features prioritized'}

FORMAT THE MESSAGE USING SLACK MARKDOWN:
- Use *bold text* for headings (e.g., *📊 Customer Feedback Analysis Complete* 🎉)
- Use bullet points (• or -) for listing items  
- Use _italic_ for less important notes
- Add a call to action like "_Check the Trello board for details!_"

DO NOT include any JSON in the message. Write a clean, readable summary for the team.
""",
            expected_output="""A JSON object with this structure:
{
  "message_sent": true or false,
  "message_preview": "Brief preview of the message sent",
  "error_message": "" 
}""",
            agent=communicator,
            output_pydantic=SlackNotificationOutput,
        )
        
        slack_crew = Crew(
            agents=[communicator],
            tasks=[slack_task],
            process=Process.sequential,
            verbose=True,
        )
        
        try:
            result = slack_crew.kickoff()
            
            if result.pydantic:
                self.state.slack_notification = result.pydantic
                print(f"\n✅ Slack notification: {'sent' if result.pydantic.message_sent else 'failed'}")
            else:
                print("\n✅ Slack notification task complete")
                
        except Exception as e:
            print(f"\n⚠️ Slack notification failed: {e}")
            # Don't fail the flow if Slack fails
            self.state.slack_notification = SlackNotificationOutput(
                message_sent=False,
                message_preview="",
                error_message=str(e)
            )

    # =========================================================================
    # STAGE 10: Final Summary
    # =========================================================================

    @listen(send_slack_notification)
    def summarize_results(self):
        """Print a final summary of the flow execution."""
        print("\n" + "="*60)
        print("🎉 CUSTOMER FEEDBACK FLOW COMPLETE!")
        print("="*60)
        
        # Build summary with structured data if available
        features_extracted = "N/A"
        features_prioritized = "N/A"
        quick_wins = "N/A"
        
        if self.state.extracted_features:
            features_extracted = str(len(self.state.extracted_features.features))
        
        if self.state.prioritized_features:
            features_prioritized = str(len(self.state.prioritized_features.prioritized_features))
            quick_wins = str(len(self.state.prioritized_features.quick_wins))
        
        # Show flow path taken
        flow_path_display = "URGENT → Escalation" if self.state.flow_path == "urgent" else "NORMAL → Standard"
        
        print(f"""
Summary:
  📥 Feedback entries processed: {self.state.feedback_count}
  🔍 Features extracted: {features_extracted}
  
  🚦 CONDITIONAL FLOW DEMO:
     Flow path taken: {flow_path_display}
     Critical issues detected: {self.state.has_critical_issues}
     Keywords found: {', '.join(self.state.critical_keywords_found) or 'None'}
     Escalation sent: {self.state.escalation_output is not None}
  
  🔗 PARALLEL ASSESSMENT DEMO (and_):
     Technical Feasibility: {self.state.technical_feasibility_score}/10
     Business Impact: {self.state.business_impact_score}/10
     Both assessments completed: {self.state.combined_assessment_complete}
  
  📊 Prioritization:
     Features prioritized: {features_prioritized}
     Quick wins identified: {quick_wins}
  
  📤 Outputs:
     📋 Trello: {self.state.trello_cards.total_created if self.state.trello_cards else 0} cards created
     💬 Slack: Team notified with summary

The AI crew has transformed raw customer feedback into:
  ✅ Actionable, prioritized feature backlog (structured JSON)
  ✅ Trello cards ready for sprint planning
  ✅ Team notification with key insights
  {"✅ CRITICAL ISSUE ESCALATION sent immediately!" if self.state.has_critical_issues else ""}
        """)
        
        return {
            "feedback_count": self.state.feedback_count,
            "extracted_features": self.state.extracted_features,
            "prioritized_features": self.state.prioritized_features,
            "slack_notification": self.state.slack_notification,
            "flow_path": self.state.flow_path,
            "escalation_output": self.state.escalation_output,
            "technical_feasibility_score": self.state.technical_feasibility_score,
            "business_impact_score": self.state.business_impact_score,
        }


def kickoff():
    """Run the Customer Feedback Flow."""
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║         🚀 CUSTOMER FEEDBACK ANALYSIS FLOW 🚀                     ║
║                                                                   ║
║  This flow demonstrates CrewAI's conditional routing:             ║
║    • @router() - Branch based on urgency detection                ║
║    • or_() - Continue when EITHER path completes                  ║
║    • and_() - Wait for BOTH parallel assessments                  ║
║                                                                   ║
║  Flow steps:                                                      ║
║    1. Analyze customer feedback sentiment                         ║
║    2. Route: URGENT (critical) or NORMAL (standard)               ║
║    3. Parallel: Technical AND Business assessments                ║
║    4. Prioritize features using RICE framework                    ║
║    5. Create Trello cards & send Slack notifications              ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    flow = CustomerFeedbackFlow()
    result = flow.kickoff()
    return result


def plot():
    """Generate a visual plot of the flow."""
    flow = CustomerFeedbackFlow()
    flow.plot()
    print("Flow diagram saved!")


def kickoff_with_custom_feedback(feedback_list: list[str]):
    """Run the flow with custom feedback data."""
    flow = CustomerFeedbackFlow()
    flow.state.raw_feedback = feedback_list
    return flow.kickoff()


if __name__ == "__main__":
    kickoff()
