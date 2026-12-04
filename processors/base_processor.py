from abc import ABC, abstractmethod


class BaseProcessor(ABC):
    """Base contract for all future document content processors."""

    @abstractmethod
    def process(self, document, record: dict, context: dict):
        """Modify the python-docx Document using one Excel record."""
        raise NotImplementedError
