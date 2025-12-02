from datetime import datetime
from langchain_core.messages import AIMessage, HumanMessage

class UserMessage(HumanMessage):
    def __init__(self, content: str, timestamp: datetime = None):
        super().__init__(content=content)
        self.sent_by = "user"
        self.sent_on = timestamp or datetime.now()


class RobotMessage(AIMessage):
    def __init__(self, content: str, timestamp: datetime = None):
        super().__init__(content=content)
        self.sent_by = "bot"
        self.sent_on = timestamp or datetime.now()