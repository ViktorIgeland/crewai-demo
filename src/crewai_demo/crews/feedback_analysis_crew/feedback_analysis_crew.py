"""Crew for analyzing customer feedback sentiment and extracting features."""
import os

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

from crewai_demo.models import FeatureExtractionOutput, SentimentAnalysisOutput

# Default LLM - can be overridden via CREWAI_LLM environment variable
DEFAULT_LLM = os.getenv("CREWAI_LLM", "gpt-4o-mini")


@CrewBase
class FeedbackAnalysisCrew:
    """Crew that analyzes customer feedback and extracts feature requests."""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def sentiment_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["sentiment_analyst"],  # type: ignore[index]
            llm=DEFAULT_LLM,
            verbose=True,
        )

    @agent
    def feature_extractor(self) -> Agent:
        return Agent(
            config=self.agents_config["feature_extractor"],  # type: ignore[index]
            llm=DEFAULT_LLM,
            verbose=True,
        )

    @task
    def analyze_sentiment(self) -> Task:
        return Task(
            config=self.tasks_config["analyze_sentiment"],  # type: ignore[index]
            output_pydantic=SentimentAnalysisOutput,
        )

    @task
    def extract_features(self) -> Task:
        return Task(
            config=self.tasks_config["extract_features"],  # type: ignore[index]
            output_pydantic=FeatureExtractionOutput,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Feedback Analysis Crew."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

