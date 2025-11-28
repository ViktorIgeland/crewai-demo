#!/usr/bin/env python
"""
Customer Feedback Analysis Flow

This flow orchestrates multiple crews to:
1. Analyze customer feedback sentiment and extract feature requests
2. Prioritize features using RICE framework
3. Create Trello cards and send Slack notifications

Usage:
    uv run feedback_flow
    uv run feedback_flow_plot
"""
from typing import Optional

from pydantic import BaseModel, Field

from crewai.flow import Flow, listen, start

from crewai_demo.crews.feedback_analysis_crew import FeedbackAnalysisCrew
from crewai_demo.crews.output_crew import OutputCrew
from crewai_demo.crews.prioritization_crew import PrioritizationCrew
from crewai_demo.flows.sample_feedback import SAMPLE_FEEDBACK
from crewai_demo.models import (
    FeatureExtractionOutput,
    PrioritizationOutput,
    SlackNotificationOutput,
    TrelloCardsOutput,
)


class CustomerFeedbackState(BaseModel):
    """State management for the Customer Feedback Flow."""
    
    # Input
    raw_feedback: list[str] = Field(default_factory=list)
    
    # After analysis crew (structured output)
    extracted_features: Optional[FeatureExtractionOutput] = None
    extracted_features_json: str = ""  # JSON serialized for passing to next crew
    
    # After prioritization crew (structured output)
    prioritized_features: Optional[PrioritizationOutput] = None
    prioritized_features_json: str = ""  # JSON serialized for passing to next crew
    
    # After output crew (structured output)
    trello_cards: Optional[TrelloCardsOutput] = None
    slack_notification: Optional[SlackNotificationOutput] = None
    
    # Metadata
    feedback_count: int = 0


class CustomerFeedbackFlow(Flow[CustomerFeedbackState]):
    """
    A flow that processes customer feedback through multiple AI crews:
    
    1. Feedback Analysis Crew: Analyzes sentiment and extracts features
    2. Prioritization Crew: Scores and ranks features using RICE
    3. Output Crew: Creates Trello cards and sends Slack notifications
    
    The flow demonstrates:
    - Multi-crew orchestration
    - State passing between crews
    - Third-party integrations (Trello, Slack)
    - Real-world business value
    """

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

    @listen(analyze_feedback)
    def prioritize_features(self):
        """Run the Prioritization Crew to score and rank features."""
        print("\n" + "="*60)
        print("📊 CREW 2: PRIORITIZATION (with planning enabled)")
        print("="*60)
        print("Agents: Technical Estimator, Product Manager")
        print("Tasks: Estimate effort, Prioritize using RICE framework")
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

    @listen(prioritize_features)
    def create_outputs(self):
        """Run the Output Crew to create Trello cards and send Slack notifications."""
        print("\n" + "="*60)
        print("📤 CREW 3: OUTPUT GENERATION")
        print("="*60)
        print("Agents: Task Creator, Team Communicator")
        print("Tasks: Create Trello cards, Send Slack summary")
        print("Tools: TrelloCreateCardTool, SlackNotifyTool")
        print("-"*60)
        
        result = (
            OutputCrew()
            .crew()
            .kickoff(inputs={
                "prioritized_features": self.state.prioritized_features_json,
                "feedback_count": self.state.feedback_count,
            })
        )
        
        # Store structured output if available
        if result.pydantic:
            self.state.slack_notification = result.pydantic
            print(f"\n✅ Output generation complete!")
            print(f"   Slack notification: {'sent' if result.pydantic.message_sent else 'failed'}")
        else:
            print("\n✅ Output generation complete!")

    @listen(create_outputs)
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
        
        print(f"""
Summary:
  📥 Feedback entries processed: {self.state.feedback_count}
  🔍 Features extracted: {features_extracted}
  📊 Features prioritized: {features_prioritized}
  ⚡ Quick wins identified: {quick_wins}
  📋 Trello: Cards created for high-priority items
  💬 Slack: Team notified with summary

The AI crew has transformed raw customer feedback into:
  ✅ Actionable, prioritized feature backlog (structured JSON)
  ✅ Trello cards ready for sprint planning
  ✅ Team notification with key insights
        """)
        
        return {
            "feedback_count": self.state.feedback_count,
            "extracted_features": self.state.extracted_features,
            "prioritized_features": self.state.prioritized_features,
            "slack_notification": self.state.slack_notification,
        }


def kickoff():
    """Run the Customer Feedback Flow."""
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║         🚀 CUSTOMER FEEDBACK ANALYSIS FLOW 🚀                     ║
║                                                                   ║
║  This flow will:                                                  ║
║    1. Analyze customer feedback sentiment                         ║
║    2. Extract and prioritize feature requests                     ║
║    3. Create Trello cards for top features                        ║
║    4. Send a Slack summary to the team                            ║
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

