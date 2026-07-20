from .configuration_reader import ConfigurationReader
from .configuration_writer import ConfigurationWriter


class Configuration(ConfigurationReader, ConfigurationWriter):
    """Full read/write configuration contract."""

    pass
