#!/usr/bin/env python
"""
Main entry point for the CrewAI Customer Feedback Demo.
Redirects to the customer feedback flow.
"""
from crewai_demo.flows.customer_feedback_flow import (
    kickoff,
    plot,
)

__all__ = ["kickoff", "plot"]

if __name__ == "__main__":
    kickoff()
