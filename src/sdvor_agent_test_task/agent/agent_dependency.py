import typing

from fastapi import Depends

from sdvor_agent_test_task.agent.agent import SQLAgent

class SQLAgentInjector:
    """
    A service that guarantees only one instance exists across the application.
    The initialization logic runs only once.
    """
    sql_agent = None
    
    def __new__(cls):
        if cls.sql_agent is None:
            cls.sql_agent = SQLAgent()
        return cls.sql_agent

    # def __call__(self):
    #     """
    #     The __call__ method allows the class to be used directly in Depends().
    #     It returns the instance itself.
    #     """
    #     return self.sql_agent


# Define the dependency type hint
SQLAgentDeps = typing.Annotated[SQLAgent, Depends(SQLAgentInjector)]

