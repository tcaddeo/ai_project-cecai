import pytest

class TestTrue:
    """
    A simple test class to verify that the testing framework is set up correctly.
    It is required by GitHub Actions to pass the Integration Tests workflow.
    """
    def test_true(self):
        assert True