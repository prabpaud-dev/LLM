from dotenv import load_dotenv
from langchain.chat_models import init_chat_model


load_dotenv()

def init_chat(model:str="gpt-6-luna",model_provider:str="openai"):
    chat_model = init_chat_model(model=model,model_provider=model_provider)
    return chat_model


def total_tokens(tracker):
    total = {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}
    for usage in tracker.usage_metadata.values():
        details = usage.get("output_token_details") or {}
        total["input_tokens"] += usage["input_tokens"]
        total["output_tokens"] += usage["output_tokens"]
        total["reasoning_tokens"] += details.get("reasoning", 0)
    return total


def add_tokens(session:dict, tokens:dict):
    for name in session:
        session[name] += tokens[name]


def format_tokens(tokens:dict):
    return " | ".join(f"{name}: {count}" for name, count in tokens.items())
