# Prompting

## System prompts and roles
A system prompt is the instruction that sets how the model should behave: its role, tone, rules, and limits. For example, you can tell it to act as a polite support assistant, to answer only from the supplied notes, and to say when it does not know. Good system prompts are clear, specific, and short enough to follow. Put the most important rules first and test them with tricky questions, because models can ignore or misread rules that are vague.

## Few-shot examples
Few-shot prompting means showing the model a few examples of the input and the output you want before asking your real question. Examples teach format and style better than long descriptions. Use two to five clear examples that cover typical cases, and include one that shows how to say it does not know. Keep the examples consistent, because the model will copy their pattern, including their mistakes.

## Asking for structured output
Applications often need output in a fixed format, such as JSON with named fields, so that code can read it. Ask for the exact fields, show an example, and tell the model to return only the structure. Then validate the result in code, because the model may still add extra text or miss a field. If parsing fails, retry or fall back to a safe default instead of crashing.

## Improving prompts with a test set
Prompt writing is an experiment, not guesswork. Keep a small set of test questions with the answers you expect, run them after every change, and compare the results. Change one thing at a time so you know what helped. Include normal questions, tricky ones, and questions the system should refuse or say it does not know. A prompt that works on three examples can still fail on the fourth, so keep adding failures to the test set.
