from typing import Literal

from langchain.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.callbacks import get_usage_metadata_callback
from pydantic import BaseModel

from common import init_chat, total_tokens, add_tokens, format_tokens


class Route(BaseModel):
    category: Literal["explain", "quiz", "chat"]
    topic: str


chat_model = init_chat()


def call(prompt:str, messages:list):
    reply = chat_model.invoke([SystemMessage(content=prompt)] + messages)
    return reply.text


# Routing: choose what to do with the message
def get_route(messages:list):
    prompt = """Classify the student's last message.
- explain: wants a concept or topic explained
- quiz: wants new practice questions
- chat: anything else, including answers to a quiz, short follow-ups and small talk
Also return the study topic (empty for chat).
Use the earlier messages to work out what words like 'it' refer to."""
    router = chat_model.with_structured_output(Route)
    return router.invoke([SystemMessage(content=prompt)] + messages)


# Parallelization: 3 calls at the same time, then 1 call to merge them
def explain(topic:str, messages:list):
    prompts = [
        f"Explain {topic} with one everyday analogy.",
        f"Explain precisely how {topic} works, in at most 5 sentences.",
        f"Name the 2 most common misconceptions about {topic} and correct them.",
    ]
    replies = chat_model.batch(prompts)

    drafts = ""
    for reply in replies:
        drafts += reply.text + "\n\n"

    return call(f"""You are a study coach. Answer the student's last message by merging
the drafts below into one clear explanation without repetition.
Follow any wishes the student gave about level, length or language.

Drafts:
{drafts}""", messages)


# Prompt chaining: write a draft, then check it
def quiz(topic:str, messages:list):
    draft = call(f"""Write quiz questions about {topic}.
Write 3 multiple-choice questions with options A-D unless the student asked for something else.
Mark the correct answers.""", messages)

    return call(f"""Check the draft quiz below. Fix wrong answers, ambiguous questions
and questions with more than one correct option.
Return only the final quiz, in the student's language, WITHOUT revealing the answers,
and invite the student to reply with theirs.

Draft:
{draft}""", messages)


def chat(messages:list):
    return call("""You are a friendly study coach. Answer briefly.
If the student is answering quiz questions from this conversation, correct them one by one.""", messages)


def ask(user_input:str, history:list):
    # only the last 20 messages are sent, to save tokens
    messages = history[-20:] + [HumanMessage(content=user_input)]

    with get_usage_metadata_callback() as tracker:
        route = get_route(messages)
        if route.category == "explain":
            answer = explain(route.topic, messages)
        elif route.category == "quiz":
            answer = quiz(route.topic, messages)
        else:
            answer = chat(messages)

    history.append(HumanMessage(content=user_input))
    history.append(AIMessage(content=answer))
    return answer, route.category, total_tokens(tracker)


if __name__ == '__main__':
    history = []
    session = {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}

    print("Welcome to the Study Coach!")
    while True:
        user_input = input("You: ")
        if user_input.lower() in {"quit","cancel"}:
            print("GoodBye!")
            break

        try:
            answer, category, tokens = ask(user_input, history)
        except Exception as e:
            print("Something went wrong, please try again:", e)
            continue

        add_tokens(session, tokens)
        print("Route:", category)
        print("Bot:", answer)
        print("\nTokens:", format_tokens(tokens))
        print("Session tokens:", format_tokens(session))
