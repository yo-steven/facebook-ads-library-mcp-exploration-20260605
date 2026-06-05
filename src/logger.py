import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Add a null handler to suppress warnings when no external handler is configured
if not logger.handlers:
    logger.addHandler(logging.NullHandler())