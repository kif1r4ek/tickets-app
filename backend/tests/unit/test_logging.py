"""Юнит-тест настройки логирования (проставление request_id по умолчанию)."""

import logging

from app.core.logging import configure_logging


def test_configure_logging_injects_default_request_id():
    configure_logging("INFO")
    record = logging.LogRecord(
        name="test", level=logging.INFO, pathname=__file__, lineno=1,
        msg="hello", args=(), exc_info=None,
    )
    # Прогоняем запись через фильтры корневого логгера.
    for filt in logging.getLogger().filters:
        filt.filter(record)
    assert record.request_id == "-"
