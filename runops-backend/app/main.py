from fastapi import FastAPI, Request, Depends, HTTPException
from app.core.config import settings
from app.core.redis import redis_client
from app.agent.brain import runops_agent
from langchain_core.messages import HumanMessage, AIMessage
from app.services.voice import voice_service
from app.services.vision import vision_service
import json

app = FastAPI(title=settings.PROJECT_NAME)

@app.on_event("startup")
async def startup():
    await redis_client.connect()

@app.on_event("shutdown")
async def shutdown():
    await redis_client.close()

@app.get("/")
async def root():
    return {"message": "RUNOPS API is live"}

@app.get("/webhooks/whatsapp")
async def verify_whatsapp(request: Request):
    # Meta's webhook verification
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")
    
    if mode == "subscribe" and token == settings.WHATSAPP_VERIFY_TOKEN:
        try:
            return int(challenge)
        except (ValueError, TypeError):
            return challenge
    raise HTTPException(status_code=403, detail="Verification failed")

@app.post("/webhooks/whatsapp")
async def handle_whatsapp(request: Request):
    payload = await request.json()
    
    try:
        entry = payload.get("entry", [{}])[0]
        change = entry.get("changes", [{}])[0]
        value = change.get("value", {})
        messages_list = value.get("messages", [])
        
        if not messages_list:
            return {"status": "ignored"}
            
        message = messages_list[0]
        from_number = message.get("from")
        session_id = from_number
        
        text = ""
        msg_type = message.get("type")
        
        if msg_type == "text":
            text = message.get("text", {}).get("body")
        elif msg_type == "audio":
            # In a real app, we'd fetch the URL using message['audio']['id']
            text = await voice_service.transcribe_audio("mock_url")
        elif msg_type == "image":
            # In a real app, we'd fetch the image data using message['image']['id']
            text = await vision_service.digitize_document(b"mock_data")
        
        if not text:
            return {"status": "ignored"}

        # Load history and state from Redis
        data_raw = await redis_client.get_session(session_id)
        data = json.loads(data_raw) if data_raw else {"history": [], "waiting_for_confirmation": False, "pending_action": None}
        
        history = data.get("history", [])
        waiting_for_confirmation = data.get("waiting_for_confirmation", False)
        pending_action = data.get("pending_action")
        
        # Convert history to LangChain messages
        messages = []
        for m in history:
            if m["type"] == "human":
                messages.append(HumanMessage(content=m["content"]))
            else:
                messages.append(AIMessage(content=m["content"]))
        messages.append(HumanMessage(content=text))
        
        # Run the agent
        config = {"configurable": {"thread_id": session_id}}
        result = await runops_agent.ainvoke(
            {
                "messages": messages,
                "business_id": 1,
                "waiting_for_confirmation": waiting_for_confirmation,
                "pending_action": pending_action
            },
            config=config
        )
        
        # Get latest response and state
        latest_response = result["messages"][-1].content
        new_waiting_for_confirmation = result.get("waiting_for_confirmation", False)
        new_pending_action = result.get("pending_action")
        
        # Save updated history and state
        updated_data = {
            "history": history + [
                {"type": "human", "content": text},
                {"type": "ai", "content": latest_response}
            ],
            "waiting_for_confirmation": new_waiting_for_confirmation,
            "pending_action": new_pending_action
        }
        await redis_client.set_session(session_id, json.dumps(updated_data))
        
        print(f"Agent response to {from_number}: {latest_response}")
        return {"status": "success", "response": latest_response}

    except Exception as e:
        print(f"Error handling WhatsApp webhook: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/chat")
async def web_chat(text: str, session_id: str = "test_user"):
    """
    Simple endpoint for web chat testing.
    """
    data_raw = await redis_client.get_session(session_id)
    data = json.loads(data_raw) if data_raw else {"history": [], "waiting_for_confirmation": False, "pending_action": None}
    
    history = data.get("history", [])
    waiting_for_confirmation = data.get("waiting_for_confirmation", False)
    pending_action = data.get("pending_action")

    messages = []
    for m in history:
        if m["type"] == "human":
            messages.append(HumanMessage(content=m["content"]))
        else:
            messages.append(AIMessage(content=m["content"]))
    
    messages.append(HumanMessage(content=text))
    
    config = {"configurable": {"thread_id": session_id}}
    result = await runops_agent.ainvoke(
        {
            "messages": messages,
            "business_id": 1,
            "waiting_for_confirmation": waiting_for_confirmation,
            "pending_action": pending_action
        },
        config=config
    )
    
    latest_response = result["messages"][-1].content
    new_waiting_for_confirmation = result.get("waiting_for_confirmation", False)
    new_pending_action = result.get("pending_action")
    
    updated_data = {
        "history": history + [
            {"type": "human", "content": text},
            {"type": "ai", "content": latest_response}
        ],
        "waiting_for_confirmation": new_waiting_for_confirmation,
        "pending_action": new_pending_action
    }
    await redis_client.set_session(session_id, json.dumps(updated_data))
    
    return {"response": latest_response}
