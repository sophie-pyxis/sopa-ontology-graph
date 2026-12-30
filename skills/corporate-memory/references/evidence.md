# Evidence base for the memory rules

The charter and the ADRs are outside this file: they change through their own process, not from literature.

| Finding | Source | Rule it supports |
|---|---|---|
| Models answer best when the relevant passage is at the start or end of the input and worse when it is in the middle; accuracy also drops as the input grows | Liu et al., "Lost in the Middle: How Language Models Use Long Contexts", TACL 12:157-173 (2024), doi 10.1162/tacl_a_00638 | order the context; trim before adding |
| Indexing text as small self-contained statements beats sentences and passages for retrieval, and helps the downstream answer for a fixed word budget | Chen et al., "Dense X Retrieval: What Retrieval Granularity Should We Use?", EMNLP 2024, arXiv 2312.06648 | one fact per line, self-contained |
| A memory that keeps two timelines (when an event happened, when it was recorded) and periods of validity, without losing old facts, handles changing knowledge and time questions better than chat-history retrieval | Rasmussen et al., "Zep: A Temporal Knowledge Graph Architecture for Agent Memory", arXiv 2501.13956 (2025) | two dates; supersede, never delete |
| Assistants often wrongly concede when a user pushes back, give feedback biased toward the user's view and copy the user's errors | Sharma et al., "Towards Understanding Sycophancy in Language Models", ICLR 2024, arXiv 2310.13548 | agreement is not evidence; re-read the source line |
| Instruction following degrades as the number of simultaneous instructions grows, with a bias toward earlier instructions | Jaroslawicz et al., "How Many Instructions Can LLMs Follow at Once?", arXiv 2507.11538 (2025) | keep each skill short; critical rules first; detail in reference files |
| The present state is the sum of a sequence of events; an accountant corrects with a new line and keeps the wrong one. The same source warns that some data must still be deleted, and that real deletion is hard because copies live in many places | Kleppmann (2017), *Designing Data-Intensive Applications*, O'Reilly, p. 460-464 | supersede, never delete; the one exception, and the list of copies |

Limits: the first two findings come from question-answering benchmarks, the third from a vendor's own paper, the fifth from a keyword-inclusion benchmark. They justify cheap habits, not guarantees.
