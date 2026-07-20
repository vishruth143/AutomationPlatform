"""Integration test for User Story 1 (P1): Configuration & Logging.

Validates quickstart.md §1 — a single, consistent configuration value is
resolved across sources; a missing required value fails fast; and log
entries from two simulated automation layers share one execution
correlation identifier.
"""

import pytest

from uap.config.configuration_exception import MissingConfigurationError
from uap.config.configuration_manager import ConfigurationManager
from uap.config.configuration_source import ConfigurationSource
from uap.config.providers.dictionary_configuration_provider import (
    DictionaryConfigurationProvider,
)
from uap.execution.correlated_logging import get_correlated_logger
from uap.execution.current import bind_execution
from uap.execution.execution_context import DefaultExecutionContext
from uap.logging.log_record import LogRecord
from uap.logging.logger import DefaultLogger


def test_configuration_precedence_resolves_a_single_consistent_value() -> None:
    config = ConfigurationManager()
    config.add_provider(
        DictionaryConfigurationProvider({"base_url": "http://file-value"}, ConfigurationSource.FILE)
    )
    config.add_provider(
        DictionaryConfigurationProvider(
            {"base_url": "http://env-value"}, ConfigurationSource.ENVIRONMENT
        )
    )

    assert config.get("base_url") == "http://env-value"


def test_missing_required_configuration_fails_fast_before_execution() -> None:
    config = ConfigurationManager()
    config.add_provider(DictionaryConfigurationProvider({"base_url": "http://x"}))

    with pytest.raises(MissingConfigurationError):
        config.validate_required(["base_url", "api_key"])


def test_logs_from_two_simulated_layers_share_the_same_correlation_id() -> None:
    records: list[LogRecord] = []
    ui_logger = DefaultLogger("ui", sink=records.append)
    api_logger = DefaultLogger("api", sink=records.append)
    context = DefaultExecutionContext()

    with bind_execution(context):
        get_correlated_logger(ui_logger).info("layer started")
        get_correlated_logger(api_logger).info("layer started")

    correlation_ids = {record.fields["correlation_id"] for record in records}
    assert correlation_ids == {context.execution_id}
