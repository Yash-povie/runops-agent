import asyncio
from app.agent.brain import runops_agent
from langchain_core.messages import HumanMessage
import os

async def test_phase2_tools():
    print("Testing Phase 2 Tools with Agent...")
    
    if not os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY") == "your_key_here":
        print("Skipping LLM test: ANTHROPIC_API_KEY not set.")
        return

    config = {"configurable": {"thread_id": "phase2_test"}}
    
    # Test case 1: Logistics
    print("\n--- Logistics Test ---")
    msg1 = [HumanMessage(content="Book a shipment for 500kg of Cotton Yarn from Surat to Nagpur using Delhivery.")]
    res1 = await runops_agent.ainvoke({"messages": msg1, "business_id": 1}, config=config)
    print(f"Agent: {res1['messages'][-1].content}")

    # Test case 2: GST
    print("\n--- GST Test ---")
    msg2 = [HumanMessage(content="What is my GST liability for April 2026?")]
    res2 = await runops_agent.ainvoke({"messages": msg2, "business_id": 1}, config=config)
    print(f"Agent: {res2['messages'][-1].content}")

if __name__ == "__main__":
    asyncio.run(test_phase2_tools())
