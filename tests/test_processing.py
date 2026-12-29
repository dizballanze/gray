"""Unittests for gray.processing."""

import logging
import pathlib
import re
from argparse import Namespace

import pytest

from gray import main, processing
from gray.formatters.trim import TrimFormatter


def test_fade_file_reports_only_modified_files(tmp_path, caplog):
    path = tmp_path / "example.py"
    path.write_text("x = 1  \n")
    formatter = TrimFormatter(Namespace(trim_leading_newlines=False))

    with caplog.at_level(logging.INFO, logger=processing.log.name):
        processing.fade_file(path, formatter)
        assert path.read_text() == "x = 1\n"
        assert caplog.messages == [f'Reformatted "{path}"']

        caplog.clear()
        processing.fade_file(path, formatter)
        assert not caplog.messages


class TestCompilePatterns:

    def test_no_patterns(self):
        assert processing._compile_patterns('', None) == []

    def test_valid_res(self):
        assert processing._compile_patterns('.', 'x') == [re.compile('.'), re.compile('x')]

    def test_invalid_re(self):
        with pytest.raises(processing.ConfigurationError):
            processing._compile_patterns('(?:', None)


def test_is_excluded(subtests):
    default_excludes = re.compile(main.DEFAULT_EXCLUDES)
    cases = (
        ('no exclude', pathlib.PurePosixPath('.git'), [], False),
        ('.git exclude', pathlib.PurePosixPath('.git'), [default_excludes], True),
        ('subdir exclude', pathlib.PurePosixPath('sub/dir/.git'), [default_excludes], True),
        ('windows include', pathlib.PureWindowsPath(r'windows\foo'), [default_excludes], False),
        ('windows exclude', pathlib.PureWindowsPath(r'windows\.git'), [default_excludes], True),
    )
    for name, path, excludes, expected in cases:
        with subtests.test(name=name):
            assert processing._is_excluded(path, excludes) is expected
