from langchain_core.callbacks import get_usage_metadata_callback
from pydantic import BaseModel

from common import init_chat, total_tokens, format_tokens


class ActionItem(BaseModel):
    task: str
    owner: str
    deadline: str


class ActionItems(BaseModel):
    items: list[ActionItem]


chat_model = init_chat()


def extract_items(notes:str):
    extractor = chat_model.with_structured_output(ActionItems)
    result = extractor.invoke(f"""Extract the action items from these meeting notes.
Do not invent owners or deadlines. Write 'unassigned' if there is no owner and 'none' if there is no deadline.

Notes: {notes}""")
    return result.items


def write_email(items:list):
    text = ""
    for item in items:
        text += f"- {item.task} | owner: {item.owner} | deadline: {item.deadline}\n"

    reply = chat_model.invoke(f"""Write a short, friendly follow-up email to the team with these action items.
Point out anything without an owner or a deadline. Return only the email.

{text}""")
    return reply.text


if __name__ == '__main__':
    example = ("ok so Ana will fix the login bug before friday. we talked about the new logo, "
               "everybody likes it. someone has to book the room for the demo. "
               "Luis sends the budget to finance, no rush")
    notes = input("Meeting notes (press Enter for an example): ") or example

    with get_usage_metadata_callback() as tracker:
        items = extract_items(notes)
        if not items:
            print("No action items found, so there is no email to write.")
        else:
            print("\nAction items:")
            for item in items:
                print("-", item.task, "|", item.owner, "|", item.deadline)
            print("\nEmail:")
            print(write_email(items))

    print("\nTokens:", format_tokens(total_tokens(tracker)))
