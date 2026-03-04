import typing

from langchain.messages import AIMessageChunk, ToolMessage
from langgraph.graph.state import CompiledStateGraph
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase

from sdvor_agent_test_task.utils import agent_utils
from sdvor_agent_test_task.config import settings


class SQLAgent:

    def __init__(self):
        self.db = SQLDatabase.from_uri(settings.database_settings.database_url)
        self.llm = init_chat_model(
            model=settings.llm_settings.model_name,
            model_provider=settings.llm_settings.model_provider,
            api_key=settings.llm_settings.api_key,
            base_url=settings.llm_settings.base_url,
            temperature=settings.llm_settings.temperature
        )
        self.toolkit = SQLDatabaseToolkit(db=self.db, llm=self.llm)
        self.tools = self.toolkit.get_tools()
        self.top_k = settings.llm_settings.top_k
        self._system_prompt = agent_utils.get_system_prompt(self.db.dialect, self.top_k)
        self.agent: CompiledStateGraph = create_agent(self.llm, self.tools, system_prompt=self._system_prompt)


    @property
    def system_prompt(self) -> str:
        return self._system_prompt 


    async def ask_agent(self, query: str) -> typing.AsyncGenerator[str]:
        async for chunk in self.agent.astream(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": query
                    }
                ]
            },
            stream_mode="messages"
        ):
            message: AIMessageChunk | ToolMessage = chunk[0]
            if isinstance(message, AIMessageChunk):
                yield message.content

