"""Small, explainable vocabulary learning and community language variation.

Words are taught with an explicit meaning and example. This is not open-ended
language acquisition; it is a bounded foundation for later social learning.
"""
from dataclasses import dataclass, field
import re


@dataclass(frozen=True)
class LearnedWord:
    word: str
    meaning: str
    example: str
    teacher_id: str
    confidence: float = 0.5
    exposures: int = 1

    def __post_init__(self):
        if not all(value.strip() for value in
                   (self.word, self.meaning, self.example, self.teacher_id)):
            raise ValueError("Word, meaning, example and teacher are required.")
        if not 0 <= self.confidence <= 1 or self.exposures < 1:
            raise ValueError("Invalid word confidence or exposure count.")


@dataclass
class PersonalLexicon:
    citizen_id: str
    words: dict[str, LearnedWord] = field(default_factory=dict)

    def __post_init__(self):
        if not self.citizen_id.strip():
            raise ValueError("Citizen ID cannot be empty.")

    def learn(self, word: str, meaning: str, example: str,
              teacher_id: str, confidence: float = 0.5) -> LearnedWord:
        key = word.casefold().strip()
        incoming = LearnedWord(key, meaning.strip(), example.strip(),
                               teacher_id, confidence)
        existing = self.words.get(key)
        if existing is None:
            self.words[key] = incoming
            return incoming
        # Repeated exposure strengthens familiarity, not certainty without limit.
        count = existing.exposures + 1
        blended = existing.confidence + (confidence - existing.confidence) / count
        updated = LearnedWord(
            key, existing.meaning, existing.example, existing.teacher_id,
            blended, count,
        )
        self.words[key] = updated
        return updated

    def understands(self, word: str) -> bool:
        return word.casefold().strip() in self.words

    def meaning_of(self, word: str) -> str | None:
        learned = self.words.get(word.casefold().strip())
        return learned.meaning if learned else None

    def interpret_text(self, text: str) -> str:
        """Expand only words explicitly present in this citizen's lexicon."""
        result = text
        for word, learned in sorted(self.words.items(), key=lambda item: len(item[0]), reverse=True):
            result = re.sub(
                rf"\\b{re.escape(word)}\\b",
                learned.meaning,
                result,
                flags=re.IGNORECASE,
            )
        return result


@dataclass
class LanguageCommunity:
    community_id: str
    expressions: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        if not self.community_id.strip():
            raise ValueError("Community ID cannot be empty.")

    def add_expression(self, standard_phrase: str, local_expression: str) -> None:
        if not standard_phrase.strip() or not local_expression.strip():
            raise ValueError("Both expressions are required.")
        self.expressions[standard_phrase.casefold().strip()] = local_expression.strip()

    def express(self, standard_phrase: str) -> str:
        phrase = standard_phrase.strip()
        return self.expressions.get(phrase.casefold(), phrase)

    def interpret(self, expression: str) -> str | None:
        key = expression.casefold().strip()
        for standard, local in self.expressions.items():
            if local.casefold() == key:
                return standard
        return None


@dataclass(frozen=True)
class Rumour:
    rumour_id: str
    proposition: str
    origin_id: str
    confidence: float
    source_ids: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.rumour_id.strip() or not self.proposition.strip() or not self.origin_id.strip():
            raise ValueError("Rumour identity and proposition are required.")
        if not 0 <= self.confidence <= 1:
            raise ValueError("Rumour confidence must be between 0 and 1.")
        if len(set(self.source_ids)) != len(self.source_ids):
            raise ValueError("Rumour sources must be unique.")

    def transmit(self, sender_id: str, receiver_id: str,
                 receiver_trust: float) -> "Rumour":
        if not sender_id.strip() or not receiver_id.strip() or sender_id == receiver_id:
            raise ValueError("Rumour transmission requires two distinct citizens.")
        if not -1 <= receiver_trust <= 1:
            raise ValueError("Trust must be between -1 and 1.")
        if sender_id in self.source_ids or sender_id == self.origin_id:
            return self
        credibility = max(0.1, min(0.9, 0.5 + 0.4 * receiver_trust))
        adjusted = 0.5 + (self.confidence - 0.5) * credibility
        return Rumour(
            self.rumour_id, self.proposition, self.origin_id, adjusted,
            self.source_ids + (sender_id,),
        )
