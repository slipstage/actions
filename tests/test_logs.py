import pytest
from loguru import logger

from actions import logs


def test_logs(capsys: pytest.CaptureFixture[str]) -> None:
    logs.setup()
    logger.debug("details")
    logger.bind(output=True).debug("{}", "from <apt> {}")
    logger.warning("careful")
    logger.error("{}", "100%\nbroken")
    err = capsys.readouterr().err
    details, output, *_ = err.splitlines()
    assert "DEBUG" in details
    assert details.endswith("details")
    assert "DEBUG" in output
    assert output.endswith("from <apt> {}")
    assert err.endswith("::warning::careful\n::error::100%25%0Abroken\n")
