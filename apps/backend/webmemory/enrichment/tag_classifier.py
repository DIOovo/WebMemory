class TagClassifier:
    RULES: tuple[tuple[set[str], tuple[str, ...]], ...] = (
        ({"kafka", "producer", "consumer", "partition", "broker", "topic"}, ("kafka", "message queue")),
        ({"openmetadata", "atlas", "lineage", "metadata", "governance"}, ("data governance", "metadata")),
        ({"python", "fastapi", "django", "flask", "pip", "pytest"}, ("python", "programming")),
        ({"rag", "embedding", "vector", "llm", "agent"}, ("ai", "rag")),
        ({"sqlite", "database", "sql", "schema", "fts5"}, ("database",)),
        ({"javascript", "typescript", "chrome", "extension", "dom"}, ("web development",)),
    )

    def classify(self, title: str, keywords: list[str]) -> list[str]:
        haystack = {word.lower() for word in keywords}
        haystack.update((title or "").lower().replace("-", " ").split())

        tags: list[str] = []
        for triggers, rule_tags in self.RULES:
            if haystack & triggers:
                for tag in rule_tags:
                    if tag not in tags:
                        tags.append(tag)
        return tags
