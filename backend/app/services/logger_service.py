import logging
import os

class LoggerService:
    def __init__(self, name="acedemy_logger", level=logging.INFO):
        """
        Initializes a console-only logger.
        
        :param name: Logger name
        :param level: Logging level (e.g., logging.INFO, logging.DEBUG)
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)

        # Prevent duplicate handlers
        if not self.logger.hasHandlers():
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(level)

            # Formatter
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
            console_handler.setFormatter(formatter)

            # Add handler
            self.logger.addHandler(console_handler)

    def info(self, message):
        """Logs an info message."""
        self.logger.info(message)

    def debug(self, message):
        """Logs a debug message."""
        self.logger.debug(message)

    def warning(self, message):
        """Logs a warning message."""
        self.logger.warning(message)

    def error(self, message):
        """Logs an error message."""
        self.logger.error(message)

    def critical(self, message):
        """Logs a critical message."""
        self.logger.critical(message)