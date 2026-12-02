from src.rag_assistant.answer import build_extractive_answer


def test_empty_results_are_handled():
    assert "could not find" in build_extractive_answer([]).lower()


def test_answer_includes_evidence_and_page():
    answer = build_extractive_answer([{"text": "Evidence sentence.", "page": 3}])
    assert "Evidence sentence." in answer
    assert "page 3" in answer
