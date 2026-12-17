from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage


load_dotenv()

def init_chat(model:str="gpt-6-luna",model_provider:str="openai"):
    chat_model = init_chat_model(model=model,model_provider=model_provider)
    return chat_model


history = []
chat_model = init_chat()

print("Welcome to the ChatBot!")
while True:
    user_input = input("You: ")
    if user_input.lower() in {"quit","cancel"}:
        print("GoodBye!")
        break

    messages = history + [HumanMessage(content=user_input)]
    reply = chat_model.invoke(messages)
    print("Bot:", reply.text)
    history.append(HumanMessage(content=user_input))
    history.append(AIMessage(content=reply.text))
