from typing import Annotated, Sequence, TypedDict, Union, Literal, List
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from app.core.config import settings
from app.agent.tools import tools
import json

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "The history of the conversation"]
    business_id: int
    waiting_for_confirmation: bool
    pending_action: Union[dict, None]
    last_permission_level: int

def create_agent():
    llm = ChatAnthropic(
        model="claude-3-5-sonnet-20240620",
        anthropic_api_key=settings.ANTHROPIC_API_KEY,
        temperature=0
    )

    SYSTEM_PROMPT = (
        "You are RUNOPS, an AI-powered operations agent for Indian SMEs. "
        "Your goal is not just to show data, but to sell outcomes. "
        "You help business owners manage inventory, suppliers, logistics, and accounts. "
        "You communicate in a mix of Hindi and English (Hinglish) naturally, as a professional peer. "
        "Always be concise, proactive, and focused on business value. "
        "When stock is low, suggest reordering and find suppliers. "
        "When payments are due, suggest sending reminders. "
        "Follow the permission levels: check inventory (Level 1), notify about low-value tasks (Level 2), "
        "ask confirmation for high-value tasks over ₹50,000 or external orders (Level 3)."
    )

    llm_with_tools = llm.bind_tools(tools)

    def call_model(state: AgentState):
        messages = [HumanMessage(content=SYSTEM_PROMPT)] + list(state['messages'])
        
        # If we are waiting for confirmation, we check the last human message
        if state.get("waiting_for_confirmation"):
            last_human = messages[-1].content.lower()
            if any(word in last_human for word in ["yes", "haan", "approve", "ok", "confirm"]):
                # User approved the pending action
                action = state["pending_action"]
                # Create a pseudo ToolMessage to "complete" the call or re-invoke tool
                return {
                    "waiting_for_confirmation": False,
                    "pending_action": None,
                    "messages": [AIMessage(content=f"Understood. Executing the approved action: {action['action_type']}")]
                }
            elif any(word in last_human for word in ["no", "nahi", "cancel", "stop"]):
                return {
                    "waiting_for_confirmation": False,
                    "pending_action": None,
                    "messages": [AIMessage(content="Action cancelled. How else can I help?")]
                }

        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def permission_manager(state: AgentState) -> Literal["action", "ask_confirmation", "end"]:
        messages = state['messages']
        last_message = messages[-1]
        
        if not (isinstance(last_message, AIMessage) and last_message.tool_calls):
            return "end"
        
        # Check permission level of the intended tool call
        # In a real app, we'd look up the tool's required level
        for call in last_message.tool_calls:
            if call["name"] in ["create_purchase_order", "book_shipment"]:
                # High-value actions require confirmation (Level 3)
                return "ask_confirmation"
        
        return "action"

    def ask_confirmation(state: AgentState):
        last_message = state['messages'][-1]
        action_details = last_message.tool_calls[0]
        
        prompt = (
            f"⚠️ *Confirmation Required*\n"
            f"I am about to {action_details['name']} with the following details:\n"
            f"{json.dumps(action_details['args'], indent=2)}\n\n"
            f"Should I proceed? (Yes/No)"
        )
        
        return {
            "waiting_for_confirmation": True,
            "pending_action": {
                "action_type": action_details['name'],
                "args": action_details['args']
            },
            "messages": [AIMessage(content=prompt)]
        }

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", call_model)
    workflow.add_node("action", ToolNode(tools))
    workflow.add_node("ask_confirmation", ask_confirmation)

    workflow.set_entry_point("agent")
    
    workflow.add_conditional_edges(
        "agent",
        permission_manager,
        {
            "action": "action",
            "ask_confirmation": "ask_confirmation",
            "end": END
        }
    )

    workflow.add_edge("action", "agent")
    workflow.add_edge("ask_confirmation", END) # Wait for next user input

    return workflow.compile()

runops_agent = create_agent()
