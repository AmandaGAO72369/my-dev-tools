from processors.base_processor import BaseProcessor


class ContentProcessor:
    """
    Executes registered processors in order.

    Version 1.0 registers no content-changing processors by default, so the
    template is copied as-is. Future processors can be registered without
    changing DocumentGenerator.
    """

    def __init__(self, processors: list[BaseProcessor] | None = None):
        self.processors = processors or []

    def register(self, processor: BaseProcessor):
        self.processors.append(processor)

    def process_document(self, document, record: dict, context: dict | None = None):
        context = context or {}
        for processor in self.processors:
            processor.process(document, record, context)
