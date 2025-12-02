from main.state import ChatState
from main.prompts import *
from main.llm import LLM
from models import RobotMessage, AIMessage
import json, random


def classify_intent(state: ChatState) -> str:
    message = state['messages'][-1]
    try:
        intent = LLM.invoke(
            INTENT_PROMPT,
            json.dumps({
            'user_message': message.content , 
            'conversation_history': [msg.content for msg in state['messages'][:-1]]
            })
        ).content
    except Exception as e:
        print(f"Error during intent classification: {e}")
        intent = "Tech Fest Info"

    return { "active_intent": intent }

def greet(state: ChatState) -> str:
    greetings = [
        "Hello! I'm Algo-Rythm, the robotic mascot of Tech Fest. How can I assist you today?",
        "Hi there! Algo-Rythm at your service. What would you like to know about Tech Fest?",
        "Hey! I'm Algo-Rythm, A friendly Tech Fest robot. How can I help you?"
    ]
    return {"messages" : [RobotMessage(content=random.choice(greetings))]}

def fest(state: ChatState) -> str:
    user_message = state['messages'][-1].content
    try:
        response = LLM.invoke(
            FEST_INFO_PROMPT,
            json.dumps({
                'user_message': user_message,
                'conversation_history': [msg.content for msg in state['messages'][:-1]]
            })
        ).content
    except Exception as e:
        print(f"Error during fest info response generation: {e}")
        response = "Sorry, There was an Internal Error of mine. Can you please ask again?"

    return {"messages" : [RobotMessage(content=response)]}

def chat(state: ChatState) -> str:
    user_message = state['messages'][-1].content
    try:
        response = LLM.invoke(
            GENERAL_CHAT_PROMPT,
            json.dumps({
                'user_message': user_message,
                'conversation_history': [msg.content for msg in state['messages'][:-1]]
            })
        ).content
    except Exception as e:
        print(f"Error during general chat response generation: {e}")
        response = "Sorry, There was an Internal Error of mine. Can you please ask again?"

    return {"messages" : [RobotMessage(content=response)]}