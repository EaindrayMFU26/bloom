import os

import pytest

from bloom.commands import release


def test_perform_release_shows_release_repository_path(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(str(tmp_path))
    commands = []

    def check_call(cmd, shell):
        commands.append(cmd)
        return 0

    monkeypatch.setattr(release.subprocess, 'check_call', check_call)
    monkeypatch.setattr(release, 'write_tracks_dict_raw', lambda tracks_dict: None)
    monkeypatch.setattr(release, 'update_summary', lambda track, repository, distro: None)
    monkeypatch.setattr(release, 'commit_summary', lambda: None)
    # Answer 'no' when asked whether to push.
    monkeypatch.setattr(release, 'maybe_continue', lambda *args, **kwargs: False)
    monkeypatch.setattr('bloom.commands.git.config.update_track', lambda track_dict: track_dict)

    tracks_dict = {'tracks': {'rolling': {}}}
    with pytest.raises(SystemExit):
        release._perform_release(
            'foo', 'rolling', 'rolling', new_track=False, interactive=True, pretend=False,
            tracks_dict=tracks_dict, override_release_repository_url=None,
            override_release_repository_push_url=None)

    out = capsys.readouterr().out
    assert "You can inspect the release repository in '{0}' before pushing.".format(os.getcwd()) in out
    assert not any(cmd.startswith('git push --all') for cmd in commands)
