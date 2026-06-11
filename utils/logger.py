import logging

# Configure the root logger once so all modules share the same format and level
logging.basicConfig(
    level=logging.DEBUG,
    format="%(levelname)s %(name)s: %(message)s",
)


def get_logger(name: str) -> logging.Logger:
    # Return a named logger — pass __name__ to identify the source module in output
    return logging.getLogger(name)
