"""Crew for creating Trello cards and sending Slack notifications."""
import os

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

from crewai_demo.models import SlackNotificationOutput, TrelloCardsOutput
from crewai_demo.tools.slack_tool import SlackNotifyTool
from crewai_demo.tools.trello_tool import TrelloCreateCardTool

# Default LLM - can be overridden via CREWAI_LLM environment variable
DEFAULT_LLM = os.getenv("CREWAI_LLM", "gpt-4o-mini")


@CrewBase
class OutputCrew:
    """Crew that creates Trello cards and sends Slack notifications."""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def task_creator(self) -> Agent:
        return Agent(
            config=self.agents_config["task_creator"],  # type: ignore[index]
            llm=DEFAULT_LLM,
            tools=[TrelloCreateCardTool()],
            verbose=True,
            max_iter=15,  # Allow more iterations to create multiple cards
        )

    @agent
    def team_communicator(self) -> Agent:
        return Agent(
            config=self.agents_config["team_communicator"],  # type: ignore[index]
            llm=DEFAULT_LLM,
            tools=[SlackNotifyTool()],
            verbose=True,
            max_iter=3,  # Limit iterations to prevent loops
        )

    @task
    def create_trello_cards(self) -> Task:
        return Task(
            config=self.tasks_config["create_trello_cards"],  # type: ignore[index]
            output_pydantic=TrelloCardsOutput,
        )

    @task
    def send_slack_summary(self) -> Task:
        return Task(
            config=self.tasks_config["send_slack_summary"],  # type: ignore[index]
            output_pydantic=SlackNotificationOutput,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Output Crew."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

