# AZ4C Campus Assignment — Level 4 HR Policy Assistant

## Project Overview

This project implements an HR Policy Assistant that answers employee questions using the current company handbook.

The assistant retrieves relevant handbook sections, generates answers using an OpenAI-compatible language model, and validates the response before returning it. If the handbook does not support an answer, the assistant safely directs the employee to HR.

## Features

- Retrieves information from numbered handbook sections.
- Keeps tables and worked examples with their relevant sections.
- Excludes superseded policies in Appendix A.
- Uses lexical retrieval with BM25-style ranking.
- Validates the answer and its section reference.
- Checks numeric claims against the retrieved evidence.
- Handles unsupported questions with an HR escalation response.
- Includes prompt-injection handling and an extractive fallback.

## Setup

Use Python 3.10 or newer. Keep the supplied `assistant/` package and required function names unchanged.

### 1. Generate your personal handbook

Use the email address that received your AZ4C invitation:

```bash
python data/generate.py --me your.invitation.email@example.com
```

Do not edit `data/handbook.md` or `data/sample_qa.json`. These files are generated for your assignment and should not be committed to GitHub.

### 2. Create a virtual environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the language model

The supplied `assistant/llm.py` uses an OpenAI-compatible endpoint and defaults to local Ollama.

Install Ollama if it is not already installed, then download the model:

```bash
ollama pull llama3.2
```

Ollama normally runs its service in the background. If it is not running, start it in a separate terminal:

```bash
ollama serve
```

The default configuration uses:

- Base URL: `http://localhost:11434/v1`
- Model: `llama3.2`

For Azure or another compatible endpoint, configure `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_API_KEY` as environment variables.

Never commit API keys or other secrets.

### 5. Run the assistant tests

From the project root, run:

```bash
python -m pytest -v
```

Or use the shorter output:

```bash
python -m pytest -q
```

## Implementation and Design

### Handbook parsing and retrieval

The handbook is divided into chunks based on its numbered sections. Tables and examples remain associated with their parent sections so that relevant policy details are not separated from their context.

Appendix A is excluded because it contains superseded policy information.

A dependency-free BM25-style lexical ranker retrieves relevant sections. The retrieval process also considers exact section numbers, heading terms, and useful query synonyms.

### Answer generation and validation

The retrieved current handbook sections are provided to the configured language model with instructions to answer only from the supplied evidence.

The implementation validates the response structure and section reference. Numeric claims are checked against the cited section.

When retrieval is weak, the model output is invalid, evidence does not support a numeric claim, or the model is unavailable, the assistant uses a safe fallback or asks the employee to contact HR rather than inventing a policy answer.

### Expected response contract

The required function is:

```python
answer(question)
```

It returns a dictionary containing:

- `answer`: a string of no more than 800 characters.
- `section`: the exact handbook section label, or `None` when the handbook does not support an answer.

Unsupported questions should receive an HR escalation response.

## Evaluation

The project includes:

- 24 additional handbook evaluation cases.
- The supplied sample question tests.
- Retrieval, parsing, numeric validation, and prompt-injection tests.

**Local test result: 39 passed, 0 failed.**

Command used:

```bash
python -m pytest -v
```

The test run completed in approximately 1.76 seconds. One deprecation warning came from the installed `anyio` pytest plugin; it did not cause any test failures.

This is the result from the local test suite, not a claim about the assignment's hidden evaluation score.

## Project Files

- `assistant/qa.py` — implementation of the required `answer(question)` contract.
- `assistant/llm.py` — supplied OpenAI-compatible language model client.
- `data/generate.py` — supplied personalized handbook generator.
- `tests/` — sample, evaluation, and retrieval/validation tests.
- `evaluation/` — additional evaluation questions, if included in the project.
- `RESEARCH.md` — retrieval approach, comparison, evaluation, and limitations.

## Challenges and Limitations

The main challenge was preventing plausible but unsupported HR answers. A policy assistant must not guess when the handbook does not contain the requested information.

Another challenge was preserving exact section references and keeping tables, exceptions, and worked examples together during retrieval.

Lexical retrieval can still miss some semantically related questions. A language model can also misunderstand complex or multi-part policy questions, which is why evidence validation and safe escalation are important.

## Future Improvements

- Benchmark lexical retrieval against an embedding-based retriever.
- Measure retrieval precision and recall on a larger reviewed dataset.
- Improve semantic evidence validation for complex, multi-part questions.
- Tune retrieval thresholds using false-positive and false-negative analysis.
- Add more paraphrased and adversarial questions to the evaluation set.

## AI Use Disclosure

ChatGPT was used to help inspect the supplied starter files, discuss retrieval and evaluation design, develop and refine implementation code, prepare additional tests, and draft documentation.

The implementation was run locally, and the reported test result reflects the actual local test run. I reviewed the changes and will explain the design choices, testing process, and limitations in the submission video.

##Demo Video Link

https://drive.google.com/drive/folders/1gxflRyQR-_jtkLX2AK9eJqALbr6gYkou?usp=sharing
