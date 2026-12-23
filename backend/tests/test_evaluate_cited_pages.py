from evaluation.evaluate_cited_pages import cites_more_than_one_page


def test_a_page_cited_twice_counts_as_one_page():
    # Prepare: the same page cited twice, as question 19 did ("15, 15"), and two different pages
    same_page_twice = [15, 15]
    two_different_pages = [15, 16]

    # Code to test: does each reply cite more than one page?
    same_page_twice_result = cites_more_than_one_page(same_page_twice)
    two_different_pages_result = cites_more_than_one_page(two_different_pages)

    # Check: a page cited twice is still one page
    assert same_page_twice_result is False
    assert two_different_pages_result is True
