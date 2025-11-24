"""
Support Agents

Supporting agents:
- Context Manager Agent: Manages dialogue context
- Completion Detector Agent: Detects session completion
- Timer Agent: Manages timing
"""

from app.agents.support.context_manager_agent import ContextManagerAgent
from app.agents.support.timer_agent import TimerAgent
from app.agents.support.completion_detector_agent import CompletionDetectorAgent

__all__ = [
    "ContextManagerAgent",
    "TimerAgent",
    "CompletionDetectorAgent",
]

