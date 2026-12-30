from rag.evaluate import failed_checks, source_ranks


def test_source_ranks_use_best_alternative():
    assert source_ranks([["b", "c"], ["x"]], ["a", "c", "b"]) == [2, None]


def test_failed_checks():
    assert failed_checks("700 שקלים", ["700|400"], ["276"]) == []
    assert len(failed_checks("276 דולר", ["700"], ["276"])) == 2
