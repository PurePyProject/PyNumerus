from importlib.metadata import requires, version

import numerus as np


def test_version_matches_metadata():
    assert np.__version__ == version("pynumerus")


def test_no_runtime_dependencies():
    assert not requires("pynumerus")
