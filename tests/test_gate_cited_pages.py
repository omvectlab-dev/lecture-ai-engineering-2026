"""第8回：出典ページ照合ルールの単体テスト。"""

import pytest

from app.gate import check_answer


@pytest.mark.parametrize(
    "answer,retrieved,expected",
    [
        ("第2回・PDF p.52", {(2, 52)}, True),
        ("第2回・PDF p.51, p.52", {(2, 51), (2, 52)}, True),
        ("第2回・PDF p.99", {(2, 52)}, False),
        ("第2回・PDF p.52, p.99", {(2, 52)}, False),
        ("第1回・PDF p.52", {(2, 52)}, False),
        ("出典のない回答です。", {(2, 52)}, False),
        ("第2回・PDF p.52", set(), False),
        ("第2回・PDF p.52、第2回・PDF p.52", {(2, 52)}, True),
        ("第1回・PDF p.10、第2回・PDF p.52",
         {(1, 10), (2, 52)}, True),
        ("第1回・PDF p.99、第2回・PDF p.52",
         {(1, 10), (2, 52)}, False),
        ("第2回・PDF p.51、p.52", {(2, 51), (2, 52)}, True),
        ("第 2 回 ・ PDF p. 52", {(2, 52)}, True),
    ],
    ids=[
        "single-valid",
        "multiple-valid",
        "unretrieved-page",
        "mixed-valid-invalid",
        "wrong-lecture",
        "no-citation",
        "empty-retrieval",
        "duplicate-citation",
        "multiple-lectures-valid",
        "multiple-lectures-invalid",
        "japanese-comma",
        "whitespace",
    ],
)
def test_cited_pages_retrieved(answer, retrieved, expected):
    checks = check_answer(
        answer,
        ["search_materials"],
        [],
        2,
        retrieved,
    )
    assert checks["cited_pages_retrieved"] is expected
