import json
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from db import get_session
from models import User, Conversation, Message
from schemas import ChatRequest, ChatResponse
from routes.auth import get_current_user
from openai import OpenAI
from config import settings
from uuid import UUID
from services import ai_tools

router = APIRouter(prefix="/api/chat", tags=["chat"])
client = OpenAI(api_key=settings.OPENAI_API_KEY)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new todo task",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "The title of the task"},
                    "description": {"type": "string", "description": "Optional description"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List existing tasks",
            "parameters": {
                "type": "object",
                "properties": {
                    "completed": {"type": "boolean", "description": "Filter by completion status"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as completed",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "string", "description": "The UUID of the task"}
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "string", "description": "The UUID of the task"}
                },
                "required": ["task_id"]
            }
        }
    }
]

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    # 1. Get or create conversation
    if request.conversation_id:
        conversation = session.get(Conversation, request.conversation_id)
        if not conversation or conversation.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(user_id=current_user.id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)

    # 2. Save user message
    user_msg = Message(conversation_id=conversation.id, role="user", content=request.message)
    session.add(user_msg)
    session.commit()

    # 3. Get history
    history = session.exec(select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at)).all()
    messages = [{"role": m.role, "content": m.content} for m in history]

    # 4. Call OpenAI with tools
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful todo assistant. Use tools to manage tasks."},
            *messages
        ],
        tools=TOOLS,
        tool_choice="auto"
    )
    
    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    if tool_calls:
        # Save assistant's intent to use tools (optional, but good for context)
        # messages.append(response_message)
        
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            
            if function_name == "add_task":
                result = ai_tools.add_task(session, current_user.id, **function_args)
            elif function_name == "list_tasks":
                result = ai_tools.list_tasks(session, current_user.id, **function_args)
            elif function_name == "complete_task":
                result = ai_tools.complete_task(session, current_user.id, **function_args)
            elif function_name == "delete_task":
                result = ai_tools.delete_task(session, current_user.id, **function_args)
            else:
                result = {"error": "Tool not found"}
            
            # Add tool response to messages for final completion
            messages.append(response_message)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": function_name,
                "content": json.dumps(result)
            })

        # Get final response from AI
        second_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful todo assistant. Use tools to manage tasks."},
                *messages
            ]
        )
        ai_content = second_response.choices[0].message.content
    else:
        ai_content = response_message.content

    # 5. Save AI message
    ai_msg = Message(conversation_id=conversation.id, role="assistant", content=ai_content)
    session.add(ai_msg)
    session.commit()

    return ChatResponse(response=ai_content, conversation_id=conversation.id)