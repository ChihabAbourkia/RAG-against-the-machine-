"""Tests for the RAG input-validation models."""

import uuid
from pathlib import Path

from src.models import (
    AnsweredQuestion,
    MinimalSource,
    RagDataset,
    UnansweredQuestion,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ANSWERED_DOCS_PATH = (
    PROJECT_ROOT / "data/datasets/AnsweredQuestions/dataset_docs_public.json"
)
UNANSWERED_DOCS_PATH = (
    PROJECT_ROOT / "data/datasets/UnansweredQuestions/dataset_docs_public.json"
)


def test_minimal_source_validates_fields() -> None:
    """Store the three required source fields."""
    source = MinimalSource(
        file_path="data/raw/vllm-0.10.1/docs/features/lora.md",
        first_character_index=10,
        last_character_index=25,
    )

    assert source.file_path == "data/raw/vllm-0.10.1/docs/features/lora.md"
    assert source.first_character_index == 10
    assert source.last_character_index == 25
    assert source.model_dump() == {
        "file_path": "data/raw/vllm-0.10.1/docs/features/lora.md",
        "first_character_index": 10,
        "last_character_index": 25,
    }


def test_unanswered_question_generates_unique_uuids() -> None:
    """Generate a different UUID for each new unanswered question."""
    first = UnansweredQuestion(question="What is vLLM?")
    second = UnansweredQuestion(question="How does batching work?")

    assert uuid.UUID(first.question_id)
    assert uuid.UUID(second.question_id)
    assert first.question_id != second.question_id


def test_unanswered_question_preserves_explicit_id() -> None:
    """Keep an explicit question ID from a dataset."""
    question = UnansweredQuestion(question_id="q1", question="What is vLLM?")

    assert question.question_id == "q1"
    assert question.question == "What is vLLM?"


def test_answered_question_stores_sources_and_answer() -> None:
    """Store ground-truth sources and an answer."""
    source = MinimalSource(
        file_path="data/raw/vllm-0.10.1/docs/features/lora.md",
        first_character_index=0,
        last_character_index=20,
    )
    question = AnsweredQuestion(
        question_id="q1",
        question="How do I load a LoRA adapter?",
        sources=[source],
        answer="Use the load endpoint.",
    )

    assert question.question_id == "q1"
    assert question.question == "How do I load a LoRA adapter?"
    assert question.sources == [source]
    assert question.answer == "Use the load endpoint."


def test_rag_dataset_accepts_unanswered_question() -> None:
    """Parse an unanswered question from dataset-shaped input."""
    dataset = RagDataset.model_validate(
        {
            "rag_questions": [
                {
                    "question_id": "q1",
                    "question": "What is vLLM?",
                }
            ]
        }
    )

    question = dataset.rag_questions[0]
    assert isinstance(question, UnansweredQuestion)
    assert not isinstance(question, AnsweredQuestion)


def test_rag_dataset_accepts_answered_question_with_extra_fields() -> None:
    """Parse answered input while ignoring public-dataset extra fields."""
    dataset = RagDataset.model_validate(
        {
            "rag_questions": [
                {
                    "question_id": "q1",
                    "question": "How do I load a LoRA adapter?",
                    "answer": "Use the load endpoint.",
                    "sources": [
                        {
                            "file_path": "data/raw/vllm-0.10.1/docs/features/lora.md",
                            "first_character_index": 0,
                            "last_character_index": 20,
                        }
                    ],
                    "difficulty": "synthetic",
                    "is_valid": True,
                }
            ]
        }
    )

    question = dataset.rag_questions[0]
    assert isinstance(question, AnsweredQuestion)
    assert question.answer == "Use the load endpoint."
    assert len(question.sources) == 1


def test_real_answered_dataset_keeps_ground_truth() -> None:
    """Load the real answered dataset without dropping sources and answers."""
    dataset = RagDataset.model_validate_json(
        ANSWERED_DOCS_PATH.read_text(encoding="utf-8")
    )

    assert len(dataset.rag_questions) == 100
    assert all(isinstance(q, AnsweredQuestion) for q in dataset.rag_questions)

    first = dataset.rag_questions[0]
    assert isinstance(first, AnsweredQuestion)
    assert first.answer
    assert first.sources


def test_real_unanswered_dataset_stays_unanswered() -> None:
    """Load the real unanswered dataset as UnansweredQuestion objects."""
    dataset = RagDataset.model_validate_json(
        UNANSWERED_DOCS_PATH.read_text(encoding="utf-8")
    )

    assert len(dataset.rag_questions) == 100
    assert all(isinstance(q, UnansweredQuestion) for q in dataset.rag_questions)
    assert not any(isinstance(q, AnsweredQuestion) for q in dataset.rag_questions)
