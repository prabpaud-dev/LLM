import asyncio
from typing import Literal

from pydantic import BaseModel

from common import init_chat


chat_model = init_chat()


def prompt_chaining():
    text = (
        "Large language models are AI systems trained on large amounts of text. "
        "They can write, translate, answer questions and summarize documents."
    )
    summary = chat_model.invoke(f"Summarize the following text in one sentence: {text}").text
    print("Summary:", summary)

    translation = chat_model.invoke(
        f"Translate the following summary into French, only return the translation, no other text: {summary}"
    ).text
    print("Translation:", translation)


class RoutingDecision(BaseModel):
    reasoning: str
    category: Literal["weather", "science", "unknown"]


def routing(query:str):
    router = chat_model.with_structured_output(RoutingDecision)
    decision = router.invoke(f"""Analyze the user query below and determine its category.
- weather: questions about weather conditions
- science: questions about science
- unknown: the category is unclear

Query: {query}""")
    print("Route:", decision.category, "-", decision.reasoning)

    if decision.category == "weather":
        prompt = f"Provide a brief weather forecast for the location mentioned in: '{query}'"
    elif decision.category == "science":
        prompt = query
    else:
        prompt = (f"The query '{query}' could not be categorized: {decision.reasoning} "
                  "Write a short helpful reply asking the user to try again.")
    print("Response:", chat_model.invoke(prompt).text)


async def parallelization():
    topic = "a friendly robot exploring a jungle"
    prompts = [
        f"Write a short, adventurous story idea about {topic}.",
        f"Write a short, funny story idea about {topic}.",
        f"Write a short, mysterious story idea about {topic}.",
    ]
    results = await asyncio.gather(*[chat_model.ainvoke(p) for p in prompts])

    ideas = ""
    for i, result in enumerate(results):
        ideas += f"Idea {i+1}: {result.text}\n"
    print(ideas)

    final = await chat_model.ainvoke(
        f"Combine the following three story ideas into a single, cohesive summary paragraph:\n{ideas}"
    )
    print("Aggregated:", final.text)


if __name__ == '__main__':
    print("Prompt Chaining")
    prompt_chaining()
    print("\nRouting")
    routing("What's the weather like in Paris?")
    routing("Explain quantum physics simply.")
    routing("asdf?")
    print("\nParallelization")
    asyncio.run(parallelization())
