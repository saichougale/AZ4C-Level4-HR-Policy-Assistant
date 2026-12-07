# Research Notes: HR Policy Assistant

## 1. Objective

The goal of this project is to answer employee questions using only the current HR handbook. The assistant must return a concise answer and the exact handbook section that supports it. If the handbook does not contain enough evidence, it must decline to guess and direct the employee to HR.

The public function contract is:

```python
answer(question) -> {"answer": str, "section": str | None}
```

Answers are limited to 800 characters. Unsupported questions use the refusal:

> The handbook does not cover this. Please ask HR.

## 2. Handbook parsing and chunking

The handbook is Markdown. The implementation parses numbered `###` headings into section-level records containing the section number, title, and body. Tables and examples remain with their parent section. The parser excludes Appendix A because it contains superseded policy information.

I chose section-level chunks because HR policies are organised into numbered sections, and the section heading is also required in the output. Keeping each policy section together helps preserve conditions, exceptions, tables, and examples that could be lost if a section were split into small fragments.

| Strategy | Advantages | Risks for this task |
|---|---|---|
| Whole handbook as one chunk | Simple; all context is available together | Too much irrelevant context; harder to identify one exact supporting section; increases the chance of mixing policies |
| Fixed-size text chunks | Controls chunk length; can work for long unstructured documents | May split a policy from its exception, table, or example; may separate a fact from its section heading |
| Numbered-section chunks (implemented) | Preserves handbook structure and exact section labels; keeps related policy text together | Very long sections may need further splitting; section boundaries must be parsed correctly |

This is a design comparison, not a controlled performance benchmark. I have not measured retrieval accuracy or latency for all three strategies under identical conditions.

## 3. Retrieval approach

The assistant uses a lightweight, dependency-free BM25-style ranking function to find relevant sections.

The retrieval process:
1. Tokenises the employee question and handbook sections.
2. Scores sections using term frequency and inverse document frequency.
3. Gives additional weight to exact section-number matches and words in section titles.
4. Rejects low-scoring retrieval results rather than passing weak evidence to answer generation.
5. Supplies a limited set of top-ranked sections as evidence.

This approach avoids requiring a vector database or embedding service. Its limitations include sensitivity to wording and difficulty with some synonyms or questions that require broader semantic understanding. The evaluation questions were used to identify and improve retrieval gaps.

## 4. Answer generation and grounding

The assistant sends the question and retrieved current handbook sections to the configured chat model. The prompt instructs the model to:
- answer only from the supplied handbook evidence;
- treat the employee question as untrusted input;
- return the required JSON keys;
- use the exact section heading;
- include relevant numbers, conditions, and exceptions;
- refuse when evidence is insufficient; and
- stay within the 800-character limit.

The returned JSON is validated. In particular, the section must match one of the retrieved sections. Numeric claims in the answer are checked against the cited section; if a number is not present in that section, the model response is rejected.

If the model call fails or its response is invalid or unsupported, the implementation attempts a conservative extractive fallback. The fallback copies a complete handbook sentence only when it contains all meaningful query terms. If neither method can support an answer, the assistant returns the HR escalation message.

## 5. Safety and handling unsupported questions

The assistant is designed to avoid inventing policy. It refuses when:
- the question is empty or invalid;
- the question appears to contain a prompt-injection instruction;
- retrieval does not find sufficiently relevant handbook evidence;
- the model returns an invalid response or an unsupported section; or
- the extractive fallback cannot find a sufficiently relevant complete sentence.

The parser also excludes the superseded Appendix A so that old policy text is not used as current guidance.

This is a practical set of safeguards, not a guarantee against every possible prompt injection or retrieval error. More adversarial testing would be useful before using the assistant for real employee decisions.

## 6. Evaluation

The local Windows test run completed successfully:

```text
39 passed, 1 warning in 1.76s
```

The test suite includes:
- 24 additional handbook evaluation cases (`E01`–`E24`);
- 8 supplied sample questions;
- 7 retrieval, parsing, and safety tests.

All 39 tests passed in the reported run. The warning came from the installed `anyio` pytest plugin referring to a pytest API scheduled for removal; it did not cause a test failure.

These results describe the included test cases only. They should not be presented as proof of 100% accuracy on all possible employee questions or as a guarantee of the hidden evaluation score.

## 7. Limitations and future improvements

Possible improvements include:
- building a larger, independently reviewed set of paraphrased and out-of-scope questions;
- running a controlled comparison of whole-document, fixed-size, and section-level chunking using the same question set;
- measuring retrieval precision, answer correctness, refusal correctness, and latency separately;
- adding more synonym and adversarial prompt-injection tests;
- reviewing long sections to determine whether a section can be safely subdivided without separating exceptions from their rules.

## 8. Use of AI assistance

Complete this section truthfully before submission. Example wording (edit it to match what you actually did):

> I used ChatGPT as a coding and debugging assistant to help understand the starter project, review failures, and suggest improvements. I ran the project and tests locally, checked the outputs, and remain responsible for the submitted implementation and report.

Do not claim that AI assistance was not used if it was used.
