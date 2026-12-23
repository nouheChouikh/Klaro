from evaluation.evaluate_search import is_found


def test_the_expected_phrase_is_found_only_when_a_chunk_holds_it():
    # Prepare: two returned chunks. Only the second one holds the expected phrase
    closest_chunks = [
        {"page_number": 3, "text": "A public cloud is open to the general public."},
        {"page_number": 4, "text": "A private cloud belongs to one organization."},
    ]

    # Code to test: look for a phrase that is in a chunk, then for one that is in none
    held_phrase_found = is_found("belongs to one organization", closest_chunks)
    missing_phrase_found = is_found("belongs to several organizations", closest_chunks)

    # Check: only the phrase a chunk holds is found
    assert held_phrase_found is True
    assert missing_phrase_found is False
