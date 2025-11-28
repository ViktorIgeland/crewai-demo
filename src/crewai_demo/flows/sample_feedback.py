"""
Sample customer feedback data for demo purposes.

This simulates real customer feedback that would typically come from:
- Support tickets
- App store reviews
- NPS surveys
- User interviews
- Social media mentions
"""

SAMPLE_FEEDBACK = [
    # CRITICAL: Security/Data loss issue - should trigger urgent escalation
    """URGENT: We just lost 2 weeks of project data! Our entire team's work vanished 
    after the app crashed during a sync. This is a CRITICAL data loss bug affecting 
    our enterprise account. We have 50+ team members who can't access their tasks. 
    Our CTO is demanding answers - this is causing significant business disruption 
    and we're considering legal action if our data isn't recovered. This needs 
    IMMEDIATE attention from your engineering team.""",
    
    # Frustrated power user
    """I've been using your project management tool for 6 months now with my team of 15. 
    The lack of dark mode is killing my eyes during late-night work sessions. Also, why 
    can't I bulk-edit tasks? I have to click into each one individually which wastes 
    so much time. The mobile app is also painfully slow - takes 5+ seconds to load my 
    dashboard. Please fix these issues, I'm considering switching to Asana.""",
    
    # Feature request with context
    """Love the product overall! One thing that would make it 10x better: integrations 
    with Slack. My team lives in Slack and having to context-switch to check task 
    updates is a pain. Would be amazing to get notifications there and maybe even 
    create tasks from Slack messages. Also, calendar sync with Google Calendar would 
    be fantastic for deadline visibility.""",
    
    # # New user confusion
    # """Just signed up yesterday. The onboarding was confusing - I couldn't figure out 
    # how to invite my team members. Had to Google it and found a 2-year-old help article 
    # that didn't match the current UI. Would really help to have tooltips or a guided 
    # tour. Also, what's the difference between 'projects' and 'workspaces'? The 
    # terminology is confusing.""",
    
    # # Positive but with suggestions
    # """Your reporting features are the best I've seen! The burndown charts helped us 
    # identify bottlenecks we didn't know we had. Would love to see more customization 
    # options though - ability to create custom fields and custom report templates would 
    # be huge for us. Also, PDF export of reports would help for stakeholder presentations.""",
    
    # # Enterprise customer pain point
    # """We're an enterprise customer paying $500/month but the permissions system is 
    # too basic for our needs. We need role-based access control - right now it's all 
    # or nothing. Our compliance team is concerned about data access. Also need audit 
    # logs to track who changed what and when. These are blockers for expanding to more 
    # teams.""",
    
    # # Mobile app feedback
    # """The mobile app needs serious work. Offline mode doesn't sync properly - I made 
    # updates on a flight and lost them all when I reconnected. Push notifications are 
    # unreliable too. On the positive side, the gesture controls for task management 
    # are intuitive. Just need reliability improvements.""",
    
    # # Automation request
    # """Would love to see automation features like Zapier has. Things like: automatically 
    # move tasks to 'Done' when a linked PR is merged, or send reminders when due dates 
    # approach. We're spending too much time on repetitive task management that could 
    # be automated. Even basic 'if this then that' rules would help.""",
    
    # # Performance complaint
    # """Loading times have gotten worse over the past month. Boards with 100+ tasks 
    # take forever to render. Our team has started avoiding the tool because of how 
    # slow it is. We're on the Pro plan expecting better performance. Please optimize!""",
    
    # # Collaboration feature request
    # """Real-time collaboration would be a game changer. When multiple people edit 
    # the same task, we get conflicts. Google Docs figured this out years ago - would 
    # love to see cursor presence and live updates. Also, @mentions in comments don't 
    # always trigger notifications.""",
    
    # # Positive review with minor feedback
    # """Switched from Jira 3 months ago and never looked back. The UI is so much cleaner 
    # and my team actually enjoys using it. Only small gripe: keyboard shortcuts could be 
    # more comprehensive. I'm a keyboard-first person and having to reach for the mouse 
    # breaks my flow. Maybe a command palette like VS Code has?""",
]


# Shorter version for quick demos
SAMPLE_FEEDBACK_SHORT = SAMPLE_FEEDBACK[:5]


# Themed feedback for specific demo scenarios
SAMPLE_FEEDBACK_MOBILE = [f for f in SAMPLE_FEEDBACK if "mobile" in f.lower() or "app" in f.lower()]
SAMPLE_FEEDBACK_ENTERPRISE = [f for f in SAMPLE_FEEDBACK if "enterprise" in f.lower() or "compliance" in f.lower() or "permission" in f.lower()]

