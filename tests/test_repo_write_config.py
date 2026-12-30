"""A config write must be remembered, so an unchanged-looking later write is not skipped.

Starbash issue #34: ``write_config()`` compared the config text against the text it last
*read* and never refreshed that after writing, so a value that returned to what was read
(target A -> B -> A) was silently not persisted - and the next process to load the repo
saw B.
"""

from pathlib import Path

from toml_repo import RepoManager, get_config_suffix, make_file_url


def _repo(directory: Path):
    """A fresh ``Repo`` over ``directory``, as a new process would see it."""
    return RepoManager().add_repo(make_file_url(directory))


def test_a_value_that_returns_to_what_was_read_is_still_written(tmp_path: Path):
    directory = tmp_path / "prefs"
    directory.mkdir()
    config_path = directory / get_config_suffix()
    config_path.write_text('[repo]\nkind = "preferences"\n')

    # The file says m42 when this process starts.
    first = _repo(directory)
    first.set("selection.targets", ["m42"])
    first.write_config()
    assert '"m42"' in config_path.read_text()

    # The user picks another value, then picks the original one back.
    page = _repo(directory)
    page.set("selection.targets", ["ngc7000"])
    page.write_config()
    page.set("selection.targets", ["m42"])
    page.write_config()

    # A later process must see m42, not the value that was written in between.
    assert _repo(directory).get("selection.targets") == ["m42"]
