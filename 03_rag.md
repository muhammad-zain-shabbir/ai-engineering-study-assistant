# Retrieval-augmented generation

## What RAG is and why it is used
Retrieval-augmented generation (RAG) gives a language model the right information at the moment of the question. First the system searches a collection of documents for the passages most related to the question. Then it places those passages in the prompt and asks the model to answer using them. RAG helps because the model's own memory can be wrong or outdated, while your documents can be current and private. It also lets you show sources so people can check the answer.

## Chunking documents
Documents are cut into smaller pieces called chunks before they are searched. Chunks that are too big mix many topics and waste space in the prompt. Chunks that are too small lose context and meaning. A common approach is to split by headings or paragraphs and keep each chunk to a few hundred words, sometimes with a small overlap between neighbors. Keeping the section title with each chunk helps both search and citations. Good chunking often matters more than the choice of model.

## Embeddings and semantic search
An embedding turns text into a list of numbers that captures its meaning, so that texts with similar meaning end up close together. To search, you embed the question and find the chunks whose numbers are closest, usually by cosine similarity. This finds relevant text even when the wording is different, for example matching "how much does it cost" with a passage about prices. Embeddings are usually stored in a vector database, or in a simple array for small projects.

## Keyword search versus semantic search
Keyword search (such as TF-IDF or BM25) matches the actual words, so it is good for exact terms like names, codes, and rare words. Semantic search matches meaning, so it is good for paraphrases but can miss exact terms. Hybrid search uses both and merges the results, for example with reciprocal rank fusion, which combines the rankings from each method. Hybrid search is a common way to make retrieval more reliable.

## Building the prompt from retrieved chunks
After retrieval, the chunks are placed in the prompt with numbers, and the model is told to answer only from them. Ask it to cite the numbers it used and to say clearly when the answer is not in the sources. Keep the instructions short, put the question at the end, and limit the number of chunks so the prompt stays focused. Showing the sources in the interface lets users verify the answer and helps you debug mistakes.

## Common RAG failure modes
RAG can fail in several ways. The right chunk may not be retrieved because of poor chunking or a wording mismatch. Retrieved chunks may be outdated or contradict each other. The model may ignore the sources and answer from memory, or mix facts from different chunks. Follow-up questions such as "what about the second one?" can fail because the search does not know the context, so it helps to rewrite them into standalone questions. When debugging, first check what was retrieved, then check what the model did with it.
