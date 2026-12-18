# LLM basics

## What is a large language model
A large language model (LLM) is a program trained on huge amounts of text to predict what comes next. Given some text, it produces the most likely continuation, one small piece at a time. Because it learned patterns of language, facts, and reasoning from its training data, it can answer questions, summarize, translate, and write code. It does not look things up unless you connect it to a tool or to documents. Its knowledge comes from training, so it can be out of date or simply wrong while sounding confident.

## Tokens and the context window
LLMs read and write in tokens, which are small pieces of text. A short word is often one token, and a long word may be several. The context window is the maximum number of tokens the model can handle at once, including your instructions, the conversation, any documents you add, and the answer. More tokens mean higher cost and more delay. If you add too much text, important details can get lost or cut off, so it is better to send only what is relevant.

## Temperature and other settings
Temperature controls how random the output is. A low temperature (near 0) makes answers more consistent and predictable, which suits factual tasks, support bots, and anything that must be repeatable. A higher temperature makes answers more varied and creative. Other settings include the maximum output length and stop sequences. For a customer-facing assistant, keep the temperature low and test the same questions several times to check that answers stay stable.

## Why LLMs make mistakes
An LLM generates text that sounds plausible, not text that has been verified. Mistakes happen when the model lacks the needed information, when its training data is old, when a question is vague, or when it is pushed to answer something it should not. It can also follow misleading instructions hidden in text it is given. The usual fixes are to supply trusted information (RAG), give clear instructions, allow the model to say it does not know, and test the results.
