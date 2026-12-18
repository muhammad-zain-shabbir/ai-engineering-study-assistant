# Agents and tools

## What an AI agent is
An AI agent is a system where a language model decides what to do next in order to reach a goal, not only what to say. It can call tools such as a calendar, a database, or a search function, look at the results, and continue until the task is done. A plain chatbot answers questions, while an agent takes actions. This power also adds risk, because mistakes now have effects in the real world.

## Function calling and tools
In function calling, you describe the available functions to the model, including their names, what they do, and their parameters. When useful, the model replies with a structured request to call one of them. Your code runs the function and returns the result, and the model uses it to continue. Clear tool descriptions and strict input validation matter a lot, because the model only knows what the descriptions say and can send wrong or unexpected values.

## The agent loop
Most agents follow a loop: understand the goal, choose an action, run a tool, observe the result, and decide whether to continue or finish. Set a maximum number of steps so the loop cannot run forever. Keep notes of what has been done so far, and handle tool errors gracefully, for example by retrying once or explaining the problem, instead of guessing a result.

## Guardrails for agents
Guardrails limit what an agent can do. Give it only the tools it needs, require confirmation before actions that are hard to undo (such as sending money or deleting data), check inputs and outputs, and log every action for review. Treat text from outside sources, such as web pages and emails, as untrusted, because it can contain instructions that try to hijack the agent. Start with narrow tasks and widen them as you gain confidence.
