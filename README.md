# CrewAI Demo - Customer Feedback Analysis Flow

A powerful multi-agent AI system built with [CrewAI](https://crewai.com) that transforms raw customer feedback into actionable product insights, with Trello and Slack integrations.

## 🚀 What This Demo Does

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                    CUSTOMER FEEDBACK ANALYSIS FLOW                           │
└──────────────────────────────────────────────────────────────────────────────┘

     ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
     │   Feedback   │ ───▶ │ Prioritiza-  │ ───▶ │    Output    │
     │   Analysis   │      │    tion      │      │    Crew      │
     │     Crew     │      │    Crew      │      │              │
     │              │      │              │      │ 🔧 Trello    │
     │ • Sentiment  │      │ • Technical  │      │ 🔧 Slack     │
     │ • Features   │      │ • RICE Score │      │              │
     └──────────────┘      └──────────────┘      └──────────────┘

Input: Customer feedback (reviews, support tickets, surveys)

Output: 
  ✅ Prioritized feature backlog with RICE scores
  ✅ Trello cards created for top features
  ✅ Slack notification sent to team
```

## 📦 Installation

Ensure you have Python >=3.10 <3.14 installed. This project uses [UV](https://docs.astral.sh/uv/) for dependency management.

```bash
# Install uv if you haven't already
pip install uv

# Install dependencies
uv sync
```

## ⚙️ Configuration

### Required: OpenAI API Key

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your-api-key-here
```

### Optional: Slack Integration

1. Create a Slack Incoming Webhook at https://api.slack.com/messaging/webhooks
2. Add to `.env`:

```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

### Optional: Trello Integration

1. Get your API key at https://trello.com/app-key
2. Generate a token using the link on that page
3. Get your board ID from the board URL (the part after `/b/`)
4. Add to `.env`:

```bash
TRELLO_API_KEY=your-api-key
TRELLO_TOKEN=your-token
TRELLO_BOARD_ID=your-board-id
```

> **Note:** The flow works without Trello/Slack configured - it will show what *would* be created/sent.

## 🏃 Running the Demo

```bash
# Run the full customer feedback analysis
uv run kickoff

# Generate a visual diagram of the flow
uv run plot
```

## 📁 Project Structure

```
src/crewai_demo/
├── crews/
│   ├── feedback_analysis_crew/    # Sentiment analysis & feature extraction
│   │   ├── config/
│   │   │   ├── agents.yaml        # Sentiment Analyst, Feature Extractor
│   │   │   └── tasks.yaml         # Analyze sentiment, Extract features
│   │   └── feedback_analysis_crew.py
│   │
│   ├── prioritization_crew/       # RICE scoring & backlog prioritization
│   │   ├── config/
│   │   │   ├── agents.yaml        # Technical Estimator, Product Manager
│   │   │   └── tasks.yaml         # Estimate effort, Prioritize features
│   │   └── prioritization_crew.py
│   │
│   └── output_crew/               # Trello & Slack integrations
│       ├── config/
│       │   ├── agents.yaml        # Task Creator, Team Communicator
│       │   └── tasks.yaml         # Create Trello cards, Send Slack
│       └── output_crew.py
│
├── flows/
│   ├── customer_feedback_flow.py  # Main flow orchestration
│   └── sample_feedback.py         # Demo feedback data
│
├── tools/
│   ├── slack_tool.py              # Slack webhook integration
│   └── trello_tool.py             # Trello API integration
│
└── main.py                        # Entry point
```

## 🤖 The AI Agents

### Crew 1: Feedback Analysis
| Agent | Role | Goal |
|-------|------|------|
| **Sentiment Analyst** | Customer Sentiment Analyst | Identify emotions, satisfaction levels, pain points |
| **Feature Extractor** | Feature Request Extractor | Extract actionable feature requests from feedback |

### Crew 2: Prioritization
| Agent | Role | Goal |
|-------|------|------|
| **Technical Estimator** | Technical Effort Estimator | T-shirt sizing, complexity assessment, risk identification |
| **Product Manager** | Senior Product Manager | RICE scoring, priority tiers, roadmap recommendations |

### Crew 3: Output
| Agent | Role | Goal |
|-------|------|------|
| **Task Creator** | Backlog Task Creator | Create well-structured Trello cards with descriptions |
| **Team Communicator** | Team Communication Specialist | Craft engaging Slack summaries for the team |

## 🔧 Customization

### Using Custom Feedback Data

```python
from crewai_demo.flows.customer_feedback_flow import kickoff_with_custom_feedback

my_feedback = [
    "Your app crashes every time I try to upload large files...",
    "Love the new dashboard! Would be great to have dark mode...",
    # ... more feedback
]

result = kickoff_with_custom_feedback(my_feedback)
```

### Modifying Agents

Edit the YAML files in each crew's `config/` directory:
- `agents.yaml` - Agent roles, goals, and backstories
- `tasks.yaml` - Task descriptions and expected outputs

## 📚 Resources

- [CrewAI Documentation](https://docs.crewai.com)
- [CrewAI GitHub](https://github.com/joaomdmoura/crewai)
- [CrewAI Discord](https://discord.com/invite/X4JWnZnxPb)

## 🎯 Demo Tips

1. **Run without integrations first** - The flow shows what would be created
2. **Set up Slack webhook** - Quick win for live demo impact
3. **Use verbose output** - Watch the agents "think" in real-time
4. **Customize sample feedback** - Use domain-specific examples for your audience
