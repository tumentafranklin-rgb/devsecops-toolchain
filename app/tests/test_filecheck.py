import pytest

from filecheck.cli import main


@pytest.fixture
def paths(tmp_path):
    folder = tmp_path / "release"
    (folder / "config").mkdir(parents=True)
    (folder / "app.txt").write_text("version 1")
    (folder / "config" / "settings.txt").write_text("safe=true")
    saved = tmp_path / "saved.json"
    assert main(["record", str(folder), str(saved)]) == 0
    return folder, saved


def verify(paths):
    folder, saved = paths
    return main(["verify", str(folder), str(saved)])


def test_unchanged_files_pass(paths, capsys):
    assert verify(paths) == 0
    assert "OK, 2 files are unchanged" in capsys.readouterr().out


def test_changed_file_is_found(paths, capsys):
    (paths[0] / "config" / "settings.txt").write_text("safe=false")
    assert verify(paths) == 1
    assert "CHANGED config/settings.txt" in capsys.readouterr().out


def test_removed_file_is_found(paths, capsys):
    (paths[0] / "app.txt").unlink()
    assert verify(paths) == 1
    assert "REMOVED app.txt" in capsys.readouterr().out


def test_added_file_is_found(paths, capsys):
    (paths[0] / "surprise.txt").write_text("who put this here?")
    assert verify(paths) == 1
    assert "ADDED surprise.txt" in capsys.readouterr().out


def test_missing_folder_is_an_error_not_a_pass(paths, tmp_path):
    assert main(["verify", str(tmp_path / "nowhere"), str(paths[1])]) == 2


def test_broken_list_is_an_error_not_a_pass(paths):
    paths[1].write_text("this is not a list")
    assert verify(paths) == 2
