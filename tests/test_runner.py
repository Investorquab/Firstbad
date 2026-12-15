import sys
from pathlib import Path

from firstbad.pypi import Release
from firstbad.runner import TestRunner
from firstbad.verdict import Status


class LocalEnvs:
    """Stand-in for EnvManager: runs tests in this interpreter, no installs."""

    extra: list = []
    python = sys.executable

    def __init__(self):
        self.calls = 0

    def ensure(self, version):
        self.calls += 1
        return Path(sys.executable)


def write(tmp_path, body):
    p = tmp_path / "t.py"
    p.write_text(body)
    return p


def test_runner_verdicts_and_cache(tmp_path):
    test = write(
        tmp_path, "import os\nassert os.environ['FIRSTBAD_VERSION'] != '2.0', 'broken in 2.0'\n"
    )
    envs = LocalEnvs()
    runner = TestRunner("pkg", test, envs=envs, cache_dir=tmp_path / "cache")
    assert runner.check(Release("1.0", "", None, False)).status is Status.OK
    bad = runner.check(Release("2.0", "", None, False))
    assert bad.status is Status.BUG and "broken in 2.0" in bad.reason
    again = TestRunner("pkg", test, envs=envs, cache_dir=tmp_path / "cache")
    hit = again.check(Release("2.0", "", None, False))
    assert hit.cached and hit.status is Status.BUG
    assert envs.calls == 2


def test_runner_timeout_and_python_requirement(tmp_path):
    test = write(tmp_path, "import time\ntime.sleep(5)\n")
    runner = TestRunner("pkg", test, envs=LocalEnvs(), cache_dir=tmp_path / "c", timeout=0.5)
    v = runner.check(Release("1.0", "", None, False))
    assert v.status is Status.CANT_RUN and "timed out" in v.reason
    v = runner.check(Release("1.1", "", "<3.0", False))
    assert v.status is Status.CANT_RUN and "needs Python" in v.reason


def test_runner_isolated_workdir(tmp_path):
    test = write(tmp_path, "import os\nassert os.getcwd() == os.environ['FIRSTBAD_WORKDIR']\n")
    runner = TestRunner("pkg", test, envs=LocalEnvs(), cache_dir=tmp_path / "c")
    assert runner.check(Release("1.0", "", None, False)).status is Status.OK
