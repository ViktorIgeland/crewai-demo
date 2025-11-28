"""Crew for prioritizing extracted features."""
import os

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

from crewai_demo.models import EffortEstimationOutput, PrioritizationOutput

# Default LLM - can be overridden via CREWAI_LLM environment variable
DEFAULT_LLM = os.getenv("CREWAI_LLM", "gpt-4o-mini")


@CrewBase
class PrioritizationCrew:
    """Crew that estimates effort and prioritizes features."""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def technical_estimator(self) -> Agent:
        return Agent(
            config=self.agents_config["technical_estimator"],  # type: ignore[index]
            llm=DEFAULT_LLM,
            verbose=True,
        )

    @agent
    def product_manager(self) -> Agent:
        return Agent(
            config=self.agents_config["product_manager"],  # type: ignore[index]
            llm=DEFAULT_LLM,
            verbose=True,
        )

    @task
    def estimate_effort(self) -> Task:
        return Task(
            config=self.tasks_config["estimate_effort"],  # type: ignore[index]
            output_pydantic=EffortEstimationOutput,
        )

    @task
    def prioritize_features(self) -> Task:
        return Task(
            config=self.tasks_config["prioritize_features"],  # type: ignore[index]
            output_pydantic=PrioritizationOutput,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Prioritization Crew with planning enabled for complex RICE scoring."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            planning=True,  # Enable planning for complex prioritization logic
        )

