# Evaluation and hallucinations

## What a hallucination is
A hallucination is an answer that sounds confident but is false or unsupported. It might be an invented fact, a fake source, or a detail that is not in the provided documents. Hallucinations are especially risky in areas such as healthcare, finance, or customer commitments, where a wrong answer can cause harm. They happen because language models produce likely-sounding text and do not automatically check facts.

## Ways to reduce hallucinations
No method removes them completely, but several reduce them. Ground answers in trusted documents with RAG. Tell the model to answer only from the sources and to say it does not know otherwise. Use a low temperature. Ask for citations and show the sources. Add a fallback that hands the person to a human when confidence is low. Test with questions that are deliberately outside the documents and check that the system declines.

## Evaluating retrieval
Before judging the whole system, check whether search finds the right chunk. Create test questions and record which chunk should be found for each. Hit rate at k measures how often the right chunk appears in the top k results. Mean reciprocal rank (MRR) rewards putting the right chunk near the top. If retrieval is weak, improve the chunking, add hybrid search, or rewrite queries before changing the prompt.

## Evaluating answers
To judge answers, build a test set of questions with expected facts, run the system, and review the results. Check whether each answer is correct, uses the sources, and declines when it should. Human review is the most reliable method. Using another model as a judge can scale the work, but the judge can be wrong or biased, so spot-check it. Track the results over time so you can see whether a change helped or hurt.
