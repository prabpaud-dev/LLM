from typing import Literal

from langchain.messages import HumanMessage, SystemMessage
from langchain_core.callbacks import get_usage_metadata_callback
from pydantic import BaseModel

from common import init_chat, total_tokens, format_tokens


class Route(BaseModel):
    category: Literal["recipe", "substitution", "food_safety", "other"]


prompts = {
    "recipe": "You write recipes. Give ingredients with quantities, then at most 6 numbered steps.",
    "substitution": "You suggest ingredient substitutes. Give up to 3, each with the ratio and how the result changes. Warn about common allergens.",
    "food_safety": "You answer food safety questions. Be cautious, give temperatures and times, and say to throw the food away when in doubt.",
    "other": "You are a kitchen assistant. Say briefly that you only help with recipes, substitutions and food safety. Do not answer the question.",
}

chat_model = init_chat()


def get_category(question:str):
    router = chat_model.with_structured_output(Route)
    route = router.invoke(f"""Classify this kitchen question.
- recipe: how to cook something or what to cook
- substitution: replacing an ingredient
- food_safety: storage, spoilage, safe temperatures
- other: anything else

Question: {question}""")
    return route.category


def get_answer(question:str, category:str):
    messages = [SystemMessage(content=prompts[category]), HumanMessage(content=question)]
    return chat_model.invoke(messages).text


if __name__ == '__main__':
    print("Welcome to the Kitchen Assistant!")
    while True:
        user_input = input("You: ")
        if user_input.lower() in {"quit","cancel"}:
            print("GoodBye!")
            break

        with get_usage_metadata_callback() as tracker:
            category = get_category(user_input)
            answer = get_answer(user_input, category)

        print("Route:", category)
        print("Bot:", answer)
        print("\nTokens:", format_tokens(total_tokens(tracker)))
