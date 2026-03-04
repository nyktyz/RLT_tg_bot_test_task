

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from sdvor_agent_test_task.agent import SQLAgent, SQLAgentDeps
import sdvor_agent_test_task.agent.schemas as agent_schemas

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/ask")
async def post_ask_agent(
    query: agent_schemas.PostAskAgent,
    sql_agent: SQLAgentDeps
) -> agent_schemas.PostAskAgentResponse:
    return StreamingResponse(
        sql_agent.ask_agent(query.query),
        media_type="text/plain"
    )


@router.get("/system_prompt")
async def get_system_prompt(
    sql_agent: SQLAgentDeps
) -> agent_schemas.GetSystemPromptResponse:
    return agent_schemas.GetSystemPromptResponse(
        prompt=sql_agent.system_prompt
    )






# async def  






