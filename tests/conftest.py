import pytest


@pytest.fixture
def sample_documents():
    return [
        {"id": "1", "text": "The refund window is 30 days."},
        {"id": "2", "text": "Our office is in Bengaluru."},
    ]

