import asyncio
import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agent.brain import runops_agent
from langchain_core.messages import HumanMessage

async def main():
    print("Testing RUNOPS Agent...")
    
    # Mocking input
    messages = [HumanMessage(content="Hello, what is my current stock of Cotton Yarn in Nagpur?")]
    
    # We need to set the ANTHROPIC_API_KEY for this to work
    if not os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY") == "your_key_here":
        print("Skipping LLM test: ANTHROPIC_API_KEY not set.")
        return

    config = {"configurable": {"thread_id": "test_session"}}
    
    try:
        result = await runops_agent.ainvoke(
            {
                "messages": messages,
                "business_id": 1,
                "waiting_for_confirmation": False,
                "pending_action": None
            },
            config=config
        )
        
        print("\nAgent Response:")
        for msg in result["messages"]:
            print(f"{msg.type}: {msg.content}")
            
    except Exception as e:
        print(f"Error during agent execution: {e}")

if __name__ == "__main__":
    asyncio.run(main())
