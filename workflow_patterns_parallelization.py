from langchain_core.callbacks import get_usage_metadata_callback

from common import init_chat, total_tokens, format_tokens


reviewers = {
    "Bugs": "logic errors and unhandled edge cases",
    "Security": "security vulnerabilities",
    "Readability": "naming, structure and clarity",
}

example_code = '''def get_user(db, n):
    q = "SELECT * FROM users WHERE name = '" + n + "'"
    return db.execute(q).fetchall()[0]
'''

chat_model = init_chat()


def review_code(code:str):
    prompts = []
    for focus in reviewers.values():
        prompts.append(f"""Review this code. Look only at {focus}.
Give at most 3 short bullet points, or say 'No issues'.

{code}""")

    # batch runs the 3 calls at the same time
    replies = chat_model.batch(prompts)

    reviews = ""
    for name, reply in zip(reviewers, replies):
        reviews += f"{name} review:\n{reply.text}\n\n"
    return reviews


def merge_reviews(reviews:str):
    reply = chat_model.invoke(f"""Merge these code reviews into one list ordered from most to least serious.
Remove duplicates and add no new issues. End with a one-line verdict.

{reviews}""")
    return reply.text


if __name__ == '__main__':
    path = input("Python file to review (press Enter for an example): ")
    if path:
        with open(path, encoding="utf-8") as file:
            code = file.read()
    else:
        code = example_code

    with get_usage_metadata_callback() as tracker:
        reviews = review_code(code)
        final_review = merge_reviews(reviews)

    print(reviews)
    print("Final review:")
    print(final_review)
    print("\nTokens:", format_tokens(total_tokens(tracker)))
