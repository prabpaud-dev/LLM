# Pt 2.1 Introduction to LLM Applications with LangChain: Final Report

## 1. Identification of Team Members

- **Member:** Prabin Paudel (individual work)
- **Work distribution:** This report (`REPORT.md`) was written by an AI assistant. 

## 2. Responses to Theoretical Questions

The answers to exercises 1 and 2 are in [Part_I_Theoretical_Foundations.md](Part_I_Theoretical_Foundations.md).

### Additions to Part I

#### Decision models

The assignment title also mentions decision models. Here the term is taken to mean a model whose output is a choice that a program acts on, instead of text for a person to read. Examples are picking a category, approving or rejecting something, or selecting the next step.

- **Main distinction:** reasoning and non-reasoning describe how a model reaches its output. A decision model is defined by what its output is used for, so either kind of LLM can play this role.
- **Typical use cases:** routing support requests, moderating content, choosing which model or prompt handles a request.
- **Design implications:** the output should be limited to a fixed set of values so that code can rely on it. A wrong decision affects every later step, so an "other" option is useful. The routers in exercises 5 and 6 are examples.

#### Instruction and format-constrained prompts

- **Instruction prompt:** "Rewrite this paragraph for a 10-year-old. Use at most three sentences." It states the task and its rules directly.
- **Format-constrained prompt:** "Return only JSON with the keys `name` and `date`." It makes the answer easy for a program to read. In LangChain, `with_structured_output` does this with a Pydantic class.

## 3. Implementation Documentation

All exercises use LangChain's `init_chat_model` with the OpenAI model `gpt-6-luna`. From exercise 4 on, `common.py` holds the model creation and the token totals, so that code exists only once.

### Exercise 3: console chatbot (`chatbot.py`)

**Description.** A console chat that remembers the conversation until the user types `quit` or `cancel`.

**Design decisions**

- The memory is a Python list of `HumanMessage` and `AIMessage` objects. The model itself stores nothing between calls, so the full list is sent on every turn.
- A question is added to the list together with its answer, after the call succeeds. The list therefore never contains a question without an answer.

**Difficulties**

- The first version sent only the last message to the model, so the bot had no memory even though a history list existed. Sending `history + [new message]` fixed it.
- The first version also read the answer from the model object instead of the reply, which stopped the program with an error.

**Check.** After "My name is Zed and I like tea", the question "What is my name and drink?" was answered correctly.

### Exercise 4: article patterns (`exercise4_patterns.py`)

**Description.** The three examples from the article, rewritten from the Gemini client to LangChain: summarize then translate, weather/science/unknown routing, and three story ideas merged into one.

**Design decisions**

- The article's JSON response schema became `with_structured_output` with a Pydantic class.
- The article's asynchronous calls became `ainvoke` with `asyncio.gather`.
- One model is used throughout, while the article uses several Gemini models. The logic of the patterns stays the same.

**Difficulties.** The article uses `await` at the top level, which works only in a notebook. A script needs `asyncio.run(...)`.

### Exercise 5: mini applications

All three patterns were implemented, although two were required.

#### Prompt chaining: meeting notes to email (`workflow_patterns_chains.py`)

**Description.** Step 1 extracts action items from messy notes. Step 2 writes a follow-up email from those items.

**Design decisions**

- Two steps make the process easier to check: the extracted facts are visible before the email is written.
- Step 1 returns structured data. Code can then see that the list is empty and stop the chain, which saves the second call.
- Step 2 receives only the extracted items, not the notes, so unrelated discussion stays out of the email.

**Check.** The example notes gave three items, and the email pointed out the missing owner and deadlines. Notes without any tasks stopped after step 1.

#### Routing: kitchen assistant (`workflow_patterns_router.py`)

**Description.** A first call classifies the question as recipe, substitution, food safety or other. The matching system prompt then answers it.

**Design decisions**

- Each category needs different rules. Food safety should be cautious, while a recipe needs quantities and steps.
- `Literal` limits the router to the four valid labels, so the code never has to interpret free text.
- The "other" route declines questions outside the topic.

**Check.** An egg substitute question, a question about chicken left out overnight and a football question went to substitution, food safety and other.

#### Parallelization: code reviewer (`workflow_patterns_parallelization.py`)

**Description.** Three calls review the same code for bugs, security and readability. A fourth call merges the reviews into one ordered list.

**Design decisions**

- The reviews do not depend on each other, so they can run at the same time.
- LangChain's `batch` runs the calls concurrently and keeps their order, without asynchronous code.
- The merging prompt forbids adding new issues, so the final list should contain only what the reviewers found.

**Check.** In the example, the merged list put the security reviewer's SQL injection finding first, followed by the bugs and then the naming problems.

### Exercise 6: Study Coach (`app.py` and `gui_app.py`)

**Description.** A study assistant that explains topics, writes quizzes and corrects the answers. It has a console version and a Streamlit version.

**How the patterns are integrated**

```
message + memory -> router -> explain -> 3 calls in parallel -> merge ------> answer
                           -> quiz ----> draft -> check and fix ------------> answer
                           -> chat ----> single call -----------------------> answer
```

- **Routing** decides how much work a message needs. Small talk does not pay for the longer pipelines.
- **Parallelization** is used for explanations. An analogy, a precise description and common misconceptions are independent of each other, so they are requested together and then merged.
- **Prompt chaining** is used for quizzes. Checking a quiz needs a finished draft, so these steps must run in order. The second call also hides the answers.

**Design decisions**

- The memory is a list, as in exercise 3. The router also receives it and returns the topic, so "Now quiz me on it" works.
- Only the last 20 messages are sent to the model, because every old message adds input tokens. The limit means that the coach forgets older parts of a long conversation.
- The logic lives in the `ask()` function in `app.py`. The Streamlit interface is the single file `gui_app.py`, which imports that function instead of copying it.
- If a call fails, the user sees an error and can continue. The memory is not changed.

**Difficulties**

- Streamlit runs the whole file again on every interaction, which would erase the conversation. The history and the token totals are therefore stored in `st.session_state`.
- The sidebar totals have to be drawn after the answer is generated. Otherwise they are one message behind.

**Check.** In the console, an explanation of photosynthesis, a quiz "on it" and the answers "1A 2B 3C" went to the three routes, and the coach corrected the answers and noticed that question 4 was still open. The Streamlit app was run with Streamlit's `AppTest` tool: an explanation, a quiz and the "New conversation" button worked. `test_app.py` checks the routing, the memory and the token totals without using the API.

### Contributions

See section 1.

## 4. Token Usage Discussion

### Mechanism

The calls run inside a `with get_usage_metadata_callback() as tracker:` block from LangChain, which records the usage that the provider reports. It also covers structured outputs and parallel calls, where counting by hand is easy to get wrong. `total_tokens()` in `common.py` turns the record into a dictionary with `input_tokens`, `output_tokens` and `reasoning_tokens`.

The chain and the code reviewer use one tracker per run, and the kitchen assistant uses one per question. The Study Coach uses one per message, and `add_tokens()` adds the result to the session total. Both numbers are displayed after each answer. If a message fails with an error, its tokens are not added to the total.

With OpenAI, reasoning tokens are already part of the output tokens. They must not be added to the total a second time.

### Results

These are single runs, so the numbers will vary.

| Run | Calls | Input | Output | Reasoning (part of output) |
|---|---|---|---|---|
| Chain: notes with 3 tasks | 2 | 268 | 276 | 115 |
| Chain: notes without tasks | 1 | 149 | 30 | 13 |
| Router: substitution | 2 | 155 | 431 | 257 |
| Router: food safety | 2 | 148 | 144 | 66 |
| Router: other | 2 | 155 | 40 | 8 |
| Parallel: code review | 4 | 357 | 693 | 417 |
| Study Coach: explain | 5 | 547 | 982 | 497 |
| Study Coach: quiz | 3 | 789 | 502 | 158 |
| Study Coach: chat | 2 | 832 | 226 | 73 |
| **Study Coach: session of 3 messages** | 10 | 2168 | 1710 | 728 |

### Insights

- **Parallel calls save time, not tokens.** The explain route and the code reviewer used the most output tokens, because each branch is paid for.
- **Reasoning is a large hidden cost.** It made up 43% of the output in the Study Coach session and 60% in the code review, although the user never sees it.
- **Memory increases the input.** The short chat reply used 832 input tokens, more than the 547 of the five-call explanation, because the earlier conversation was sent with both of its calls.
- **Stopping early pays off.** The chain used 30 output tokens instead of 276 when there was nothing to do.
- **Possible saving:** the router makes a simple choice, so a smaller model could be tested for that step.

## 5. Optional: LLM Evaluation Techniques (exercise 7)

| Method | Strengths | Weaknesses | Use it for |
|---|---|---|---|
| **Automated: rules and exact match** | Cheap, fast, repeatable | Cannot judge open text | Labels, JSON format, a router's choices |
| **Automated: similarity to a reference answer** (BLEU, ROUGE, embeddings) | Cheap on large test sets | Needs reference answers; may punish a good answer with different wording | Translation, summaries |
| **Automated: LLM as a judge** | Handles open text at scale | Can be biased, for example by answer order or length; must be compared with human ratings | Comparing prompts or models |
| **Human: expert review with a rubric** | Best for correctness and nuance | Slow, expensive, reviewers may disagree | High-risk topics, creating a trusted test set |
| **Human: user feedback and A/B tests** | Shows real usefulness | Needs real users; feedback is noisy | Applications already in use |

A practical combination is to run automated checks on every change, use an LLM judge for open answers, and have people review a sample regularly. For the Study Coach, the router could be tested with a list of labeled messages, while quiz correctness would need an expert or a validated judge.

## 6. References

- P. Schmid, *Zero to One: Learning Agentic Patterns*, 2025. https://www.philschmid.de/agentic-pattern
- LangChain documentation. https://docs.langchain.com
- Streamlit documentation. https://docs.streamlit.io
- T. Brown et al., *Language Models are Few-Shot Learners*, 2020. https://arxiv.org/abs/2005.14165
- J. Wei et al., *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*, 2022. https://arxiv.org/abs/2201.11903
- L. Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, 2023. https://arxiv.org/abs/2306.05685
- https://www.narrativa.com/ai-reasoning-vs-non-reasoning-models-key-differences-explained/