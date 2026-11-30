# RAG Project Roadmap Checklist

This file tracks the mandatory implementation of the 42 project **RAG against the Machine**.

Status legend:

- `[x]` = finished and verified
- `[ ]` = not started
- `[-]` = blocked or needs a decision

## Important rules

- [ ] Implement only the mandatory part.
- [ ] Do not implement any bonus feature:
  - [ ] No semantic embeddings.
  - [ ] No vector database.
  - [ ] No hybrid retrieval.
  - [ ] No neural search.
  - [ ] No incremental indexing.
  - [ ] No bonus caching layer.
  - [ ] No local HTTP API.
- [ ] Use Python 3.10+.
- [ ] Use `uv` as the package manager.
- [ ] Use Python Fire for the CLI.
- [ ] Use tqdm for long-running operations.
- [ ] Use Pydantic for exchanged data models.
- [ ] Add type hints and PEP 257 docstrings to Python functions/classes.
  - [ ] Docstrings must document purpose, parameters, and returns.
- [ ] Use context managers for file handles and other resources.
- [ ] Keep the code simple and beginner-friendly.
- [ ] Preserve existing working code.
- [ ] Do not modify the vendored vLLM repository except when copying it as data.

## Chosen technical decisions

- [x] Retrieval method: **BM25** using `rank_bm25`.
  - [x] Reason: it is lexical, small, simple, and does not need embeddings or a vector database.
- [x] Default maximum chunk size: `2000` characters.
- [ ] Effective hard cap: `min(--max_chunk_size, 2000)` characters.
  - [ ] A larger user value must still never produce a source longer than 2000 characters.
- [x] Chunk end index convention: `last_character_index = first_character_index + len(chunk_text)`.
  - [x] This matches the provided ground-truth spans, where the end is exclusive.
- [ ] Single-query `search` and `answer`: print JSON to stdout.
  - [ ] Also accept optional `--save_directory` so results can be saved when requested.
- [ ] Corpus path strategy: copy the provided nested vLLM tree into `data/raw/vllm-0.10.1/`.
  - [ ] This keeps source paths exactly like `data/raw/vllm-0.10.1/docs/...`.

## Target project structure

```text
rag/
├── src/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── models.py
│   ├── io_utils.py
│   ├── chunking.py
│   ├── indexing.py
│   ├── retrieval.py
│   ├── generation.py
│   ├── dataset.py
│   └── evaluation.py
├── tests/
│   ├── test_models.py
│   ├── test_chunking.py
│   ├── test_retrieval.py
│   ├── test_evaluation.py
│   └── test_cli_edge_cases.py
├── data/
│   ├── raw/
│   │   └── vllm-0.10.1/
│   ├── processed/
│   ├── datasets/
│   │   ├── AnsweredQuestions/
│   │   └── UnansweredQuestions/
│   └── output/
│       ├── search_results/
│       └── search_results_and_answer/
├── pyproject.toml
├── uv.lock
├── Makefile
├── .gitignore
├── README.md
└── ROADMAP.md
```

---

# Stage 1 — Inspect repository and architecture

Goal: understand what already exists before changing anything.

## Why this matters

The repository currently contains the subject, the vLLM corpus, and public datasets, but no root-level RAG project implementation. Modifying the vendored vLLM source would be a mistake because it is data, not our solution.

## Files inspected

- [x] `en.subject.txt`
- [x] `vllm-0.10.1/vllm-0.10.1/`
- [x] `datasets_public/datasets_public/public/`
- [x] `.vscode/settings.json`
- [x] Existing root-level Python/config/documentation files

## What we found

- [x] No `src/` package exists.
- [x] No root `pyproject.toml` exists.
- [x] No `uv.lock` exists.
- [x] No root `Makefile`, `.gitignore`, or `README.md` exists.
- [x] No Python Fire CLI exists.
- [x] No Pydantic models exist.
- [x] No indexing, chunking, retrieval, generation, or evaluation code exists.
- [x] The official subject is `en.subject.txt`.
- [x] The corpus is currently nested under `vllm-0.10.1/vllm-0.10.1/`.
- [x] Dataset source paths require the prefix `data/raw/vllm-0.10.1/`.

## Done criteria

- [x] Current architecture explained.
- [x] Missing mandatory requirements identified.
- [x] Smallest implementation plan defined.

---

# Stage 2 — Create root setup and Pydantic models

## Goal

Create the minimal Python project skeleton and implement all required data models.

## Why this matters

Every later stage exchanges data: questions, sources, search results, and answers. Defining the models first prevents inconsistent JSON schemas.

## Files to create

- [ ] `pyproject.toml`
- [ ] `src/__init__.py`
- [ ] `src/models.py`
- [ ] `tests/test_models.py`

## Implementation details

### `pyproject.toml`

Add:

- [ ] Project name, version, and description.
- [ ] `requires-python = ">=3.10"`.
- [ ] Runtime dependencies:
  - [ ] `pydantic`
  - [ ] `fire`
  - [ ] `tqdm`
  - [ ] `rank-bm25`
  - [ ] `transformers`
  - [ ] `torch`
- [ ] Development dependencies:
  - [ ] `pytest`
  - [ ] `flake8`
  - [ ] `mypy`

### `src/models.py`

Implement exactly these models from the subject:

- [ ] `MinimalSource`
  - [ ] `file_path: str`
  - [ ] `first_character_index: int`
  - [ ] `last_character_index: int`
- [ ] `UnansweredQuestion`
  - [ ] `question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))`
  - [ ] `question: str`
- [ ] `AnsweredQuestion(UnansweredQuestion)`
  - [ ] `sources: list[MinimalSource]`
  - [ ] `answer: str`
- [ ] `RagDataset`
  - [ ] `rag_questions: list[AnsweredQuestion | UnansweredQuestion]`
- [ ] `MinimalSearchResults`
  - [ ] `question_id: str`
  - [ ] `question: str`
  - [ ] `retrieved_sources: list[MinimalSource]`
- [ ] `MinimalAnswer(MinimalSearchResults)`
  - [ ] `answer: str`
- [ ] `StudentSearchResults`
  - [ ] `search_results: list[MinimalSearchResults]`
  - [ ] `k: int`
- [ ] `StudentSearchResultsAndAnswer`
  - [ ] `search_results: list[MinimalAnswer]`
  - [ ] `k: int`

### Extra-field handling

- [ ] Public datasets contain extra fields like `difficulty` and `is_valid`.
- [ ] Use Pydantic's default behavior or explicit `extra="ignore"`.
- [ ] Do not use `extra="forbid"`, because it would reject provided datasets.

## Tests

- [ ] Test that `MinimalSource` stores exact paths and indexes.
- [ ] Test that `UnansweredQuestion` generates a UUID when no ID is given.
- [ ] Test that `AnsweredQuestion` accepts sources and answer.
- [ ] Test that `RagDataset` accepts both answered and unanswered questions.
- [ ] Test that extra fields in dataset JSON do not break parsing.

## Commands

```bash
uv sync
uv run pytest tests/test_models.py
uv run flake8 .
uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
```

## Done criteria

- [ ] `uv sync` works from the repository root.
- [ ] All 8 required models exist with correct names and fields.
- [ ] Model tests pass.
- [ ] flake8 passes.
- [ ] mypy passes with the required command.

---

# Stage 3 — Prepare data directories and file reading

## Goal

Put the corpus and datasets into the expected layout and implement safe file reading helpers.

## Why this matters

The grader compares `file_path` verbatim. If our paths do not start with `data/raw/vllm-0.10.1/`, retrieval results will not match ground truth.

## Files/directories to create or fill

- [ ] `data/raw/vllm-0.10.1/`
- [ ] `data/processed/`
- [ ] `data/datasets/AnsweredQuestions/`
- [ ] `data/datasets/UnansweredQuestions/`
- [ ] `data/output/search_results/`
- [ ] `data/output/search_results_and_answer/`
- [ ] `src/io_utils.py`

## Data copy checklist

- [ ] Copy `vllm-0.10.1/vllm-0.10.1/` into `data/raw/vllm-0.10.1/`.
- [ ] Copy public answered docs dataset into `data/datasets/AnsweredQuestions/`.
- [ ] Copy public answered code dataset into `data/datasets/AnsweredQuestions/`.
- [ ] Copy public unanswered docs dataset into `data/datasets/UnansweredQuestions/`.
- [ ] Copy public unanswered code dataset into `data/datasets/UnansweredQuestions/`.
- [ ] Verify that a known path such as `data/raw/vllm-0.10.1/docs/features/lora.md` exists.
- [ ] Do not commit model weights or generated outputs.

## `src/io_utils.py` responsibilities

- [ ] Find supported source files:
  - [ ] `.py`
  - [ ] `.md`
  - [ ] `.txt`
  - [ ] No `.rst` files were found in the provided corpus, so no `.rst` support is needed.
- [ ] Return paths relative to the project root using POSIX separators.
- [ ] Read text with:
  - [ ] `encoding="utf-8"`
  - [ ] `newline=""`
  - [ ] a context manager (`with open(...)`)
- [ ] Do not strip or normalize file content.
- [ ] Save JSON with UTF-8 and indentation.
- [ ] Load JSON with clear errors for:
  - [ ] missing file
  - [ ] malformed JSON
  - [ ] wrong schema

## Edge cases

- [ ] Empty raw directory returns no files instead of crashing.
- [ ] Missing dataset path gives a friendly error.
- [ ] Malformed JSON gives a friendly error.
- [ ] Unsupported file extensions are skipped.

## Done criteria

- [ ] Expected directories exist.
- [ ] Raw corpus exists under `data/raw/vllm-0.10.1/`.
- [ ] Relative source paths match subject examples.
- [ ] File reading preserves exact text and character offsets.

---

# Stage 4 — Implement Python code chunking

## Goal

Split Python source files into chunks that never exceed the effective limit `min(--max_chunk_size, 2000)`.

## Why this matters

Retrieval results must be at most 2000 characters. A single over-long source invalidates the whole output.

## Files to modify

- [ ] `src/chunking.py`
- [ ] `tests/test_chunking.py`

## Simplest implementation

- [ ] Read the Python file text.
- [ ] Split into lines while keeping newline characters.
- [ ] Accumulate lines into a chunk until adding the next line would exceed the effective limit.
- [ ] Prefer starting a new chunk at:
  - [ ] blank lines
  - [ ] top-level `def`
  - [ ] top-level `class`
- [ ] If one line is longer than the effective limit, split that line into smaller pieces.
- [ ] Track `first_character_index` and `last_character_index` exactly.

## Important details

- [ ] `first_character_index` is the index in the original file where the chunk starts.
- [ ] `last_character_index` is exclusive.
- [ ] For every chunk:
  - [ ] `chunk_text == original_text[first_character_index:last_character_index]`
  - [ ] `last_character_index - first_character_index <= min(max_chunk_size, 2000)`
- [ ] Do not remove comments, whitespace, or indentation.
- [ ] Do not rewrite code formatting.

## Tests

- [ ] Small Python file produces correct chunks.
- [ ] Long single line is split safely.
- [ ] No chunk exceeds `min(max_chunk_size, 2000)`.
- [ ] Every chunk text reconstructs exactly from the original text.
- [ ] Source path is preserved unchanged.

## Done criteria

- [ ] Python chunker works on synthetic files.
- [ ] Python chunker works on real vLLM files.
- [ ] All chunks obey the effective cap `min(max_chunk_size, 2000)`.

---

# Stage 5 — Implement Markdown/text chunking

## Goal

Split Markdown and text files using a different, simple strategy based on headings and paragraphs, with the same effective cap `min(--max_chunk_size, 2000)`.

## Why this matters

The subject requires two distinct chunking strategies: one for Python code and one for Markdown/text.

## Files to modify

- [ ] `src/chunking.py`
- [ ] `tests/test_chunking.py`

## Simplest implementation

- [ ] Split text into blocks separated by blank lines.
- [ ] Keep heading lines attached to the following block when possible.
- [ ] Accumulate blocks until adding the next block would exceed the effective limit.
- [ ] Hard-split oversized blocks by character slices.
- [ ] Preserve original character positions.

## Important details

- [ ] Do not strip paragraph text before assigning offsets.
- [ ] Do not lowercase or normalize text.
- [ ] Keep Markdown headings because they help BM25 match documentation questions.
- [ ] Every chunk width must be `<= min(max_chunk_size, 2000)`.
- [ ] Every chunk must reconstruct exactly from the original file.

## Tests

- [ ] Markdown with headings and paragraphs produces sensible chunks.
- [ ] Oversized paragraph is split safely.
- [ ] `.txt` files use the same chunker.
- [ ] No chunk exceeds `min(max_chunk_size, 2000)`.
- [ ] Offsets reconstruct exact text.

## Done criteria

- [ ] Markdown/text chunker is clearly different from the Python chunker.
- [ ] All chunks obey the effective cap `min(max_chunk_size, 2000)`.
- [ ] Chunk offsets are exact.

---

# Stage 6 — Implement index persistence and indexing pipeline

## Goal

Read the corpus, chunk every supported file, build a BM25 index, and persist everything under `data/processed/`.

## Why this matters

Search commands should not re-chunk and re-tokenize the whole corpus every time. The subject requires the index to be persisted under `data/processed/`.

## Files to modify

- [ ] `src/indexing.py`
- [ ] `src/cli.py` later will call this stage

## Files produced

- [ ] `data/processed/chunks.jsonl`
- [ ] `data/processed/bm25.pkl`
- [ ] `data/processed/metadata.json`

## Index format

### `chunks.jsonl`

Each line should contain:

- [ ] `text`
- [ ] `file_path`
- [ ] `first_character_index`
- [ ] `last_character_index`

### `metadata.json`

Store:

- [ ] `max_chunk_size`
- [ ] `effective_max_chunk_size = min(max_chunk_size, 2000)`
- [ ] number of chunks
- [ ] number of files
- [ ] retrieval method name

### `bm25.pkl`

- [ ] Store the fitted BM25 object.
- [ ] Use only local generated files.
- [ ] Do not accept arbitrary pickle files from user input.

## Pipeline steps

- [ ] Get all supported raw files.
- [ ] For each file, show tqdm progress.
- [ ] Choose Python or Markdown/text chunker by file extension.
- [ ] Generate chunks with exact source metadata and the effective cap.
- [ ] Tokenize each chunk.
- [ ] Build BM25 index.
- [ ] Save chunks, metadata, and BM25 state.

## Performance target

- [ ] Whole corpus indexing takes at most 5 minutes.

## Done criteria

- [ ] `index --max_chunk_size 2000` completes successfully.
- [ ] If `--max_chunk_size` is larger than 2000, the effective cap is still 2000.
- [ ] Index files exist under `data/processed/`.
- [ ] Indexing time is measured and recorded in the README later.
- [ ] No chunk exceeds 2000 characters.

---

# Stage 7 — Implement BM25 lexical retrieval

## Goal

Given a query, rank chunks by lexical relevance and return the top-k chunks.

## Why this matters

This is the core retrieval component. It must be lexical only: no embeddings, vector database, or neural search.

## Files to modify

- [ ] `src/retrieval.py`
- [ ] `tests/test_retrieval.py`

## Simplest implementation

- [ ] Load `bm25.pkl` and `chunks.jsonl`.
- [ ] Tokenize the query using the same tokenizer used during indexing.
- [ ] Ask BM25 for scores.
- [ ] Pair scores with chunk metadata.
- [ ] Sort by score descending.
- [ ] Return the first `k` chunks.

## Tokenizer

- [ ] Lowercase words.
- [ ] Keep identifiers and numbers.
- [ ] Use a simple regex such as words, underscores, and digits.
- [ ] Use the exact same tokenizer for indexing and querying.

## Important details

- [ ] Every returned result must be a `MinimalSource`.
- [ ] Preserve exact `file_path`.
- [ ] Preserve exact character range.
- [ ] Never return a source longer than 2000 characters.
- [ ] If `k == 0`, return an empty list.
- [ ] If query is empty or has no useful tokens, return an empty list.
- [ ] If index is missing, give a friendly error.

## Tests

- [ ] A relevant synthetic chunk ranks above irrelevant chunks.
- [ ] `k=0` returns empty results.
- [ ] Empty query returns empty results.
- [ ] Returned sources never exceed `min(max_chunk_size, 2000)`.

## Done criteria

- [ ] Retrieval is lexical only.
- [ ] Results are ranked.
- [ ] Top-k works.
- [ ] Source metadata is preserved exactly.

---

# Stage 8 — Implement single-query search

## Goal

Expose retrieval for one query.

## Why this matters

The CLI requires `search <query> --k`.

## Files to modify

- [ ] `src/cli.py`
- [ ] `src/dataset.py` or a small helper for building search result objects
- [ ] `tests/test_cli_edge_cases.py`

## Behavior

- [ ] Validate `k`.
- [ ] Treat empty/whitespace-only query as empty results.
- [ ] Generate a question ID with UUID.
- [ ] Create `MinimalSearchResults`.
- [ ] Wrap it in `StudentSearchResults`.
- [ ] Print JSON to stdout.
- [ ] If `--save_directory` is provided, save JSON there.

## Output schema

```json
{
  "search_results": [
    {
      "question_id": "q1",
      "question": "How to configure OpenAI server?",
      "retrieved_sources": [
        {
          "file_path": "data/raw/vllm-0.10.1/...",
          "first_character_index": 123,
          "last_character_index": 456
        }
      ]
    }
  ],
  "k": 10
}
```

## Edge cases

- [ ] Empty query does not crash.
- [ ] Nonsense query does not crash.
- [ ] `k=0` returns empty sources.
- [ ] Negative `k` gives a friendly error or returns empty results.
- [ ] Missing index gives a friendly error.

## Done criteria

- [ ] `uv run python -m src search "..." --k 5` works.
- [ ] Output validates as `StudentSearchResults`.
- [ ] No traceback appears for expected edge cases.

---

# Stage 9 — Implement dataset search

## Goal

Run retrieval for every question in a dataset and save the results as JSON.

## Why this matters

The evaluator runs batch search over dataset files. This is the most important command for retrieval grading.

## Files to modify

- [ ] `src/dataset.py`
- [ ] `src/cli.py`

## Behavior

- [ ] Load `--dataset_path` into `RagDataset`.
- [ ] Validate `k`.
- [ ] Iterate over `rag_questions` with tqdm.
- [ ] For each question:
  - [ ] keep its original `question_id`
  - [ ] retrieve top-k sources
  - [ ] build `MinimalSearchResults`
- [ ] Wrap all results in `StudentSearchResults`.
- [ ] Save to `save_directory / dataset_path.name`.

## Required command

```bash
uv run python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions
```

## Important details

- [ ] Output filename should be the same as the input dataset filename.
- [ ] Do not hardcode dataset paths.
- [ ] Do not hardcode save paths.
- [ ] Use the dataset scope in `--save_directory` to avoid overwrites.
- [ ] Preserve question IDs exactly from the dataset.

## Edge cases

- [ ] Missing dataset file gives a friendly error.
- [ ] Malformed JSON gives a friendly error.
- [ ] Dataset with zero questions produces valid empty `StudentSearchResults`.
- [ ] Invalid `k` does not crash.

## Done criteria

- [ ] Batch search completes for all four public datasets.
- [ ] Output validates as `StudentSearchResults`.
- [ ] All source paths and character ranges are correct.

---

# Stage 10 — Implement Qwen3 answer generation

## Goal

Generate a grounded natural-language answer for one query using retrieved chunks as context.

## Why this matters

The mandatory generation model is `Qwen/Qwen3-0.6B`. Answers must be based on retrieved sources and should avoid hallucinations.

## Files to modify

- [ ] `src/generation.py`
- [ ] `src/cli.py`
- [ ] `tests/test_generation.py` optional

## Simplest implementation

- [ ] Load tokenizer and model with `AutoTokenizer` and `AutoModelForCausalLM`.
- [ ] Default model name: `Qwen/Qwen3-0.6B`.
- [ ] Retrieve top-k chunks.
- [ ] Read each chunk text from `data/processed/chunks.jsonl`.
- [ ] Build a prompt containing:
  - [ ] the question
  - [ ] numbered context chunks
  - [ ] file path and character range for each chunk
  - [ ] instruction to answer only from context
  - [ ] instruction to say the answer is unknown if context is insufficient
- [ ] Generate a short answer.
- [ ] Wrap output in `StudentSearchResultsAndAnswer`.

## Prompt style

Use a simple instruction:

```text
Answer the question using only the context below.
If the context does not contain enough information, say:
"I don't know based on the provided sources."

Question:
...

Context:
[1] file_path: ... range: ...
text
```

## Important details

- [ ] Do not ask the model to invent extra facts.
- [ ] Do not parse the model output into a new schema; wrap the generated string in `MinimalAnswer`.
- [ ] Keep context within a reasonable token budget.
- [ ] If model loading fails, print a friendly error.
- [ ] Do not include model weights in the repository.

## Done criteria

- [ ] `answer <query> --k` works.
- [ ] Answer is grounded in retrieved chunks.
- [ ] Output validates as `StudentSearchResultsAndAnswer`.

---

# Stage 11 — Implement dataset answer generation

## Goal

Generate answers for all questions in a saved `StudentSearchResults` file.

## Why this matters

The evaluator uses `answer_dataset` after `search_dataset`.

## Files to modify

- [ ] `src/cli.py`
- [ ] `src/generation.py` helpers as needed

## Behavior

- [ ] Load `--student_search_results_path` into `StudentSearchResults`.
- [ ] For each `MinimalSearchResults`:
  - [ ] collect retrieved chunk texts from the index
  - [ ] generate an answer
  - [ ] build `MinimalAnswer`
- [ ] Use tqdm progress.
- [ ] Wrap all results in `StudentSearchResultsAndAnswer`.
- [ ] Save to `save_directory / input_path.name`.

## Required command

```bash
uv run python -m src answer_dataset \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --save_directory data/output/search_results_and_answer/UnansweredQuestions
```

## Edge cases

- [ ] Missing search results file gives a friendly error.
- [ ] Malformed JSON gives a friendly error.
- [ ] Empty search results produces valid empty output.
- [ ] Missing chunk text skips that context safely.

## Done criteria

- [ ] Batch answer generation completes.
- [ ] Output validates as `StudentSearchResultsAndAnswer`.
- [ ] Input question IDs and retrieved sources are preserved.

---

# Stage 12 — Implement local evaluation and recall@k

## Goal

Provide `evaluate` for local testing of retrieval quality.

## Why this matters

The subject requires docs recall@5 at least 80% and code recall@5 at least 50%. The official moulinette is used during defense, but our own evaluation helps verify progress.

## Official evaluation workflow

- [ ] Keep the official workflow separate from this local `evaluate` command:
  - [ ] `search_dataset` reads a `data/datasets/UnansweredQuestions/` dataset.
  - [ ] Moulinette compares those student results against the matching `data/datasets/AnsweredQuestions/` dataset.
  - [ ] The student results come first; the AnsweredQuestions ground truth comes second.
  - [ ] `answer_dataset` then uses the saved UnansweredQuestions search results.
- [ ] This local `evaluate` command is only for our own testing.

## Files to modify

- [ ] `src/evaluation.py`
- [ ] `src/cli.py`
- [ ] `tests/test_evaluation.py`

## Recall rule

For each question:

- [ ] Match student results to ground truth by `question_id`.
- [ ] Compare each ground-truth source with each retrieved source in the top k results.
- [ ] A retrieved source matches only when both are true:
  - [ ] same `file_path`
  - [ ] IoU `>= 0.05`
- [ ] Compute IoU like this:
  - [ ] `ground_truth_width = last_character_index - first_character_index`
  - [ ] `retrieved_width = last_character_index - first_character_index`
  - [ ] `start = max(ground_truth_first_character_index, retrieved_first_character_index)`
  - [ ] `end = min(ground_truth_last_character_index, retrieved_last_character_index)`
  - [ ] `intersection = max(0, end - start)`
  - [ ] `union = ground_truth_width + retrieved_width - intersection`
  - [ ] `iou = intersection / union` when `union > 0`, otherwise `0`
- [ ] Different file path never counts, even if character ranges overlap.
- [ ] One ground-truth source is found once if any top-k retrieved source matches it.
- [ ] `recall@k = found_ground_truth_sources / all_ground_truth_sources` for that question.

## Behavior

- [ ] Load student search results.
- [ ] Load ground-truth `RagDataset`.
- [ ] Match questions by `question_id`.
- [ ] Report recall@1, recall@3, recall@5, and recall@10.
- [ ] Print a short summary.

## Local evaluation command

```bash
uv run python -m src evaluate \
  --student_search_results_path data/output/search_results/AnsweredQuestions/dataset_docs_public.json \
  --dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json
```

## Important detail

- [ ] Never import or call the moulinette.

## Done criteria

- [ ] Local recall matches simple hand-tested cases.
- [ ] Evaluation handles missing IDs gracefully.
- [ ] No moulinette import exists anywhere in `src/`.

---

# Stage 13 — Finish CLI integration and edge-case handling

## Goal

Connect all commands through Python Fire and make expected failures graceful.

## Why this matters

The subject requires `uv run python -m src <command>` and says the CLI must not crash with unhandled tracebacks.

## Files to modify

- [ ] `src/__main__.py`
- [ ] `src/cli.py`

## Required commands

- [ ] `index --max_chunk_size`
- [ ] `search <query> --k`
- [ ] `search_dataset --dataset_path --k --save_directory`
- [ ] `answer <query> --k`
- [ ] `answer_dataset --student_search_results_path --save_directory`
- [ ] `evaluate --student_search_results_path --dataset_path`

## CLI checklist

- [ ] `src/__main__.py` calls `Fire(cli)`.
- [ ] All commands use type hints.
- [ ] All commands have PEP 257 docstrings with purpose, parameters, and returns.
- [ ] `k` is validated.
- [ ] `max_chunk_size` is validated and positive, and the indexer uses `min(max_chunk_size, 2000)`.
- [ ] Empty query is handled.
- [ ] Nonsense query is handled.
- [ ] Missing files are handled.
- [ ] Malformed JSON is handled.
- [ ] Missing index is handled.
- [ ] Model loading failure is handled.
- [ ] Output directories are created if needed.
- [ ] No unhandled traceback appears for expected errors.

## Done criteria

- [ ] Every mandatory command runs.
- [ ] Every command prints a useful message or valid JSON.
- [ ] Edge cases do not crash.

---

# Stage 14 — Makefile, linting, tests, and README

## Goal

Add project tooling and documentation required by the subject.

## Files to create

- [ ] `Makefile`
- [ ] `.gitignore`
- [ ] `README.md`
- [ ] all test files listed in the target structure

## Makefile targets

- [ ] `install`
  - [ ] runs `uv sync`
- [ ] `run`
  - [ ] runs a simple project command, for example indexing or CLI help
- [ ] `debug`
  - [ ] runs the module with `pdb`
- [ ] `clean`
  - [ ] removes `__pycache__`, `.mypy_cache`, `.pytest_cache`
- [ ] `lint`
  - [ ] runs exact required commands:

```bash
flake8 .
mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
```

## `.gitignore` checklist

- [ ] Ignore `__pycache__/`
- [ ] Ignore `.venv/`
- [ ] Ignore `.pytest_cache/`
- [ ] Ignore `.mypy_cache/`
- [ ] Ignore `data/processed/`
- [ ] Ignore `data/output/`
- [ ] Do not ignore `data/raw/vllm-0.10.1/`; the evaluator needs the corpus to build the index.
- [ ] Ignore large model/cache files
- [ ] Keep empty data directories with `.gitkeep` where needed

## README checklist

The README must be in English.

- [ ] First line exactly follows the required italicized format:

```text
*This project has been created as part of the 42 curriculum by <login1>[, <login2>[, <login3>[...]]].*
```

- [ ] Description section.
- [ ] Instructions section.
- [ ] Resources section listing classic references, documentation, articles, and tutorials.
- [ ] AI usage description specifying the tasks and project parts where AI was used.
- [ ] System architecture section.
- [ ] Chunking strategy section.
- [ ] Retrieval method section.
- [ ] Performance analysis section.
- [ ] Design decisions section.
- [ ] Challenges faced section.
- [ ] Example usage section.

## README topics to document

- [ ] Why BM25 was chosen.
- [ ] Why no embeddings or vector database are used.
- [ ] How Python chunking works.
- [ ] How Markdown/text chunking works.
- [ ] How character positions are preserved.
- [ ] How recall@k is computed locally.
- [ ] Measured indexing time.
- [ ] Measured retrieval time for 200 questions.
- [ ] Public dataset recall@5 results.
- [ ] The effect of smaller chunk sizes on recall@k.
- [ ] The exact CLI commands.

## Done criteria

- [ ] `make install` works.
- [ ] `make lint` passes.
- [ ] `make clean` works.
- [ ] README contains every required section.

---

# Stage 15 — Final mandatory requirements audit

## Goal

Verify every mandatory requirement before declaring the project complete.

## Structure audit

- [ ] `src/` exists.
- [ ] `data/raw/` exists.
- [ ] `data/processed/` exists.
- [ ] `data/datasets/` exists.
- [ ] `data/output/` exists.
- [ ] `pyproject.toml` exists.
- [ ] `uv.lock` exists.
- [ ] `Makefile` exists.
- [ ] `.gitignore` exists.
- [ ] `README.md` exists.

## Code quality audit

- [ ] Expected exceptions are handled gracefully.
- [ ] File handles and other resources use context managers.
- [ ] Functions/classes have type hints and PEP 257 docstrings with purpose, parameters, and returns.

## Model audit

- [ ] `MinimalSource` exists.
- [ ] `UnansweredQuestion` exists.
- [ ] `AnsweredQuestion` exists.
- [ ] `RagDataset` exists.
- [ ] `MinimalSearchResults` exists.
- [ ] `MinimalAnswer` exists.
- [ ] `StudentSearchResults` exists.
- [ ] `StudentSearchResultsAndAnswer` exists.

## Indexing audit

- [ ] Python files are indexed.
- [ ] Markdown/text files are indexed.
- [ ] Two different chunkers exist.
- [ ] `--max_chunk_size` works with the effective cap `min(--max_chunk_size, 2000)`.
- [ ] Default max chunk size is 2000.
- [ ] No chunk is larger than `min(--max_chunk_size, 2000)`.
- [ ] Index is stored under `data/processed/`.
- [ ] Whole corpus indexing is under 5 minutes.

## Retrieval audit

- [ ] BM25 is implemented.
- [ ] No embeddings are used.
- [ ] No vector database is used.
- [ ] No hybrid retrieval is used.
- [ ] Query is processed.
- [ ] Chunks are ranked.
- [ ] Top-k results are returned.
- [ ] Exact file paths are preserved.
- [ ] Correct character ranges are returned.
- [ ] No source longer than 2000 characters is returned.

## Generation audit

- [ ] Default model is `Qwen/Qwen3-0.6B`.
- [ ] Retrieved chunks are passed as context.
- [ ] Prompt asks for grounded answers.
- [ ] Output uses `StudentSearchResultsAndAnswer`.
- [ ] Model failure is handled gracefully.

## CLI audit

- [ ] Python Fire is used.
- [ ] `index` works.
- [ ] `search` works.
- [ ] `search_dataset` works.
- [ ] `answer` works.
- [ ] `answer_dataset` works.
- [ ] `evaluate` works.
- [ ] tqdm is used for long operations.
- [ ] All paths are configurable.
- [ ] No dataset path is hardcoded.
- [ ] Empty query is handled.
- [ ] Invalid values are handled.
- [ ] Missing files are handled.
- [ ] Malformed JSON is handled.
- [ ] No unhandled traceback appears for expected errors.

## Output audit

- [ ] Search JSON validates as `StudentSearchResults`.
- [ ] Answer JSON validates as `StudentSearchResultsAndAnswer`.
- [ ] Every source has:
  - [ ] `file_path`
  - [ ] `first_character_index`
  - [ ] `last_character_index`
- [ ] Paths start with `data/raw/vllm-0.10.1/`.
- [ ] `last_character_index - first_character_index <= 2000` for every source.
- [ ] Chunk text reconstructs exactly from the original file.

## Performance audit

- [ ] Indexing time is under 5 minutes.
- [ ] Retrieval for 200 questions is under 90 seconds.
- [ ] Docs recall@5 is at least 80%.
- [ ] Code recall@5 is at least 50%.

## Bonus exclusion audit

- [ ] No semantic embeddings.
- [ ] No hybrid retrieval.
- [ ] No incremental indexing.
- [ ] No bonus caching.
- [ ] No local HTTP API.
- [ ] No moulinette import or call.

## Submission audit

- [ ] The required corpus under `data/raw/vllm-0.10.1/` is present and not ignored.
- [ ] No model weights are committed.
- [ ] No generated outputs are committed.

## Commands to run

```bash
uv sync
uv run pytest
uv run flake8 .
uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

uv run python -m src index --max_chunk_size 2000
uv run python -m src search "How does vLLM serve OpenAI-compatible APIs?" --k 5
uv run python -m src search_dataset --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json --k 10 --save_directory data/output/search_results/UnansweredQuestions
uv run python -m src answer "How does vLLM serve OpenAI-compatible APIs?" --k 5
uv run python -m src answer_dataset --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json --save_directory data/output/search_results_and_answer/UnansweredQuestions
uv run python -m src evaluate --student_search_results_path data/output/search_results/AnsweredQuestions/dataset_docs_public.json --dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json
```

## Done criteria

- [ ] Every mandatory box above is checked.
- [ ] Every command passes.
- [ ] Remaining missing requirements are documented before submission.
