import asyncio
import os
from app.agent.brain import runops_agent
from langchain_core.messages import HumanMessage, AIMessage

async def run_test_scenario(scenario_name, messages, state=None):
    print(f"\n>>> Scenario: {scenario_name}")
    config = {"configurable": {"thread_id": "test_thread"}}
    
    if not state:
        state = {
            "messages": [],
            "business_id": 1,
            "waiting_for_confirmation": False,
            "pending_action": None
        }

    for msg_text in messages:
        print(f"User: {msg_text}")
        state["messages"].append(HumanMessage(content=msg_text))
        
        # Run agent
        result = await runops_agent.ainvoke(state, config=config)
        
        # Update state
        state["messages"] = result["messages"]
        state["waiting_for_confirmation"] = result.get("waiting_for_confirmation", False)
        state["pending_action"] = result.get("pending_action")
        
        last_ai_msg = [m for m in state["messages"] if isinstance(m, AIMessage)][-1]
        print(f"Agent: {last_ai_msg.content}")

async def main():
    if not os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY") == "your_key_here":
        print("Skipping final tests: ANTHROPIC_API_KEY not set.")
        return

    # Scenario 1: Inventory -> PO -> Confirmation
    await run_test_scenario(
        "Inventory to PO Confirmation",
        [
            "Nagpur mein kitna cotton yarn bacha hai?",
            "Mehta Traders ko 5 MT ke liye PO bhej do.",
            "Yes, proceed."
        ]
    )

    # Scenario 2: Payment & Logistics
    await run_test_scenario(
        "Payment & Logistics",
        [
            "Sharma Ji se 25,000 ka payment collect karna hai.",
            "Ek shipment book kar do Surat se Mumbai, 200kg, Delhivery se."
        ]
    )

    # Scenario 3: Audit Query
    await run_test_scenario(
        "Audit Log Query",
        [
            "Pichle 7 din mein tumne kya kya kiya?"
        ]
    )

if __name__ == "__main__":
    asyncio.run(main())
