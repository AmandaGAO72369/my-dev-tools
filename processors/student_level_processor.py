from processors.base_processor import BaseProcessor


class StudentLevelProcessor(BaseProcessor):
    """
    Reserved extension point for Chinese listening/speaking/reading/writing
    levels. Future implementation can map Excel columns to target Word table
    cells, for example Listening, Speaking, Reading and Writing.
    """

    def __init__(self, column_to_skill: dict[str, str] | None = None):
        self.column_to_skill = column_to_skill or {}

    def process(self, document, record: dict, context: dict):
        # Intentionally no-op in version 1.0.
        # Future: locate the appropriate Word table and populate skill levels.
        return
