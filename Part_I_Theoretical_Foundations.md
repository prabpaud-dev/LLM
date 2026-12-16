# Part I. Theoretical Foundations

### 1- Non-Reasoning and Reasoning LLMs

## Main Distinctions

### Non-Reasoning LLMs

Non-reasoning models generate responses mainly by using patterns learned during training. They are often fast and useful for straightforward tasks, such as summarizing text, answering simple questions, or classifying information.

They may be less reliable when a task requires several connected steps or careful planning. However, the capabilities of models vary, so a non-reasoning model may still handle some complex tasks well.

### Reasoning LLMs

Reasoning models are designed to spend more effort on tasks that involve multiple steps, such as solving difficult problems or making plans. This extra processing can make them slower, but it may help them produce better results on some complex tasks.

Some reasoning models are trained with methods such as reinforcement learning, where their responses can be rewarded based on whether they reach a correct or useful result. The exact training methods differ between models.

## Typical Use Cases
![img.png](images/img.png)

### Non-Reasoning Models

- Summarizing or rewriting text
- Classifying information
- Answering straightforward questions
- Handling tasks where speed is important

### Reasoning Models

- Solving multi-step problems
- Comparing several options with multiple constraints
- Planning a sequence of actions
- Working through tasks where a mistake could have several causes

## Implications for Designing LLM-Based Applications

When choosing a model for an application, consider the complexity of the task, response time, cost, and the level of accuracy needed.

A fast model may be suitable for a high-volume feature that handles straightforward requests. A reasoning model may be more suitable when users ask questions that require several steps or careful planning. Developers should test candidate models on realistic examples from their application before choosing one.

# 2. Prompting Techniques for Non-Agentic Applications

1. Basic prompting strategies relevant for non-agentic applications (e.g., instruction
prompts, zero-shot, few-shot, format-constrained prompts).
## Prompting Techniques for Non-Agentic Applications

### Level 1: Zero-Shot Prompting

**What it is:**  
Give the model an instruction without examples.

**When to use it:**  
For straightforward tasks such as classification, question answering, translation, and summarization.

**Purpose:**  
To get a response with a short, direct prompt. It is often efficient because you do not need to include examples.

**Example:**

> Classify this text as positive, negative, or neutral:  
> “I think the vacation was okay.”

**Possible output:**

> Neutral

**Best practice:**  
Try zero-shot prompting first. If the results do not follow your instructions or meet your needs, add context, examples, or a more specific output format.

---

### Level 2: Few-Shot Prompting

**What it is:**  
Few-shot prompting gives the model a few examples of a task before asking it to handle a new input.

**When to use it:**  
Use it when a direct instruction is not producing consistent results, or when you need the model to follow a particular pattern, style, or specialized format.

**Purpose:**  
The examples show the model what kind of input and output you expect. They guide the response without retraining the model.

**Example:**

Extract the device ID from each log.

Log: Device GDO-12345 connected  
Device ID: GDO-12345

Log: Device GDO-99887 error  
Device ID: GDO-99887

Log: Device GDO-45678 firmware updated  
Device ID:

**Expected answer:**  
GDO-45678

**Best practices:**

- Keep the examples consistent in their labels, spacing, and capitalization.
- Use examples that represent different kinds of inputs.
- For classification tasks, include examples for each possible label.

---

### Level 3: Chain-of-Thought Prompting

**What it is:**  
Chain-of-thought prompting asks the model to work through a problem in steps before providing its answer.

**When to use it:**  
It may be useful for arithmetic, multi-step logic, and other tasks where the answer depends on several steps.

**Purpose:**  
Breaking a problem into steps can help organize the response. It does not guarantee that the model’s answer or explanation will be correct, so important results should still be checked.

**Example:**

Question: When I was 6, my sister was half my age. Now I am 70. How old is my sister?

**Answer:**  
When I was 6, my sister was 3, so she is 3 years younger than me. The age difference stays the same. If I am 70, my sister is 67.

**Best practice:**  
Ask for a brief explanation of the key steps when it helps the user understand or check the answer.

## Purpose of the Prompting Strategies

Each prompting technique helps guide the model in a different way:

- **Instruction prompts** clearly state the task and any rules the model should follow.
- **Zero-shot prompting** checks whether the model can complete a task from instructions alone, without examples.
- **Few-shot prompting** uses examples to show the model the expected pattern, style, or answer.
- **Format-constrained prompting** asks for a specific response structure, such as a list, table, or JSON object.
- **Chain-of-thought prompting** asks for key steps to be explained for a task that involves multiple stages.

These strategies aim to make the model’s response more relevant, consistent, or easier to use. The best choice depends on the task.

## General Recommendations for Prompt Design

- State the task clearly and use specific language.
- Include relevant context and avoid unrelated details.
- Tell the model who the response is for, if that affects the wording.
- Specify the output format, length, or tone when needed.
- Start with a simple prompt, then add examples or constraints if the result needs improvement.
- For few-shot prompts, use clear and representative examples.
- Try the prompt with different inputs, including unusual cases.
- Check the responses for accuracy; a well-written prompt does not guarantee a correct answer.