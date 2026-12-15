import pytest
from loguru import logger

import logs


def test_logs(capsys: pytest.CaptureFixture[str]) -> None:
    logs.setup()
    logger.debug("details")
    logger.bind(output=True).debug("{}", "from <apt> {}")
    logger.warning("careful")
    logger.error("{}", "100%\nbroken")
    err = capsys.readouterr().err
    assert "details" in err
    assert "from <apt> {}\n" in err
    assert err.endswith("::warning::careful\n::error::100%25%0Abroken\n")
