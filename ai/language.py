"""A small, explainable English language layer for citizen communication.

Version one maps structured meanings to simple sentences and recognises a
limited set of phrase patterns. It is deliberately not presented as general
human-level language understanding.
"""
from dataclasses import dataclass, field
from enum import Enum
import re


class Intent(str, Enum):
    GREETING = "greeting"
    QUESTION = "question"
    REQUEST = "request"
    CLAIM = "claim"
    THANKS = "thanks"
    APOLOGY = "apology"
    DISAGREEMENT = "disagreement"
    FAREWELL = "farewell"
    FEELING = "feeling"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class MeaningFrame:
    intent: Intent
    topic: str = ""
    detail: str = ""
    emotion: str = ""
    def __post_init__(self):
        if not isinstance(self.intent, Intent):
            raise TypeError("intent must be an Intent value.")
        if any(not isinstance(v, str) for v in (self.topic, self.detail, self.emotion)):
            raise TypeError("Meaning fields must be strings.")


@dataclass(frozen=True)
class LanguageStyle:
    formality: float = 0.5
    warmth: float = 0.5
    directness: float = 0.5
    vocabulary: tuple[str, ...] = ()
    def __post_init__(self):
        for value in (self.formality, self.warmth, self.directness):
            if not 0 <= value <= 1:
                raise ValueError("Language style values must be between 0 and 1.")


@dataclass(frozen=True)
class Utterance:
    speaker_id: str
    listener_id: str
    text: str
    meaning: MeaningFrame
    world_time: int = 0
    def __post_init__(self):
        if not self.speaker_id.strip() or not self.listener_id.strip():
            raise ValueError("Speaker and listener IDs cannot be empty.")
        if not self.text.strip() or self.world_time < 0:
            raise ValueError("Utterance text must be non-empty and time non-negative.")


class LanguageEngine:
    """Template-based English generation and deliberately limited parsing."""
    def __init__(self):
        self._turn = 0
        self._patterns = (
            (Intent.GREETING, ("hello", "hi", "good morning", "good evening")),
            (Intent.THANKS, ("thank you", "thanks")),
            (Intent.APOLOGY, ("i am sorry", "i'm sorry", "sorry")),
            (Intent.FAREWELL, ("goodbye", "bye", "see you")),
            (Intent.DISAGREEMENT, ("i disagree", "that is not true", "i don't think so")),
        )

    def generate(self, meaning: MeaningFrame, style: LanguageStyle | None = None) -> str:
        style = style or LanguageStyle()
        self._turn += 1
        topic = meaning.topic.strip()
        detail = meaning.detail.strip()
        if meaning.intent == Intent.GREETING:
            options = ("Hello.", "Hi there.", "Good to see you.")
            if style.formality > .7:
                options = ("Good day.", "Hello. It is good to see you.")
            text = options[self._turn % len(options)]
        elif meaning.intent == Intent.QUESTION:
            if style.directness < .35:
                text = f"Would you tell me about {topic}?" if topic else "Would you tell me what you think?"
            else:
                text = f"What do you think about {topic}?" if topic else "What do you think?"
        elif meaning.intent == Intent.REQUEST:
            if style.directness > .75:
                text = f"Please help me with {topic}." if topic else "Please help me."
            elif style.directness < .35:
                text = f"Might you help me with {topic}?" if topic else "Might you help me?"
            else:
                text = f"Could you help me with {topic}?" if topic else "Could you help me?"
        elif meaning.intent == Intent.CLAIM:
            text = detail or (f"I think {topic}." if topic else "I have something to share.")
        elif meaning.intent == Intent.THANKS:
            text = "Thank you." if style.formality > .6 else "Thanks."
        elif meaning.intent == Intent.APOLOGY:
            text = "I apologise." if style.formality > .6 else "I'm sorry."
        elif meaning.intent == Intent.DISAGREEMENT:
            text = f"I see it differently: {detail}" if detail else "I see it differently."
        elif meaning.intent == Intent.FAREWELL:
            text = "Until we meet again." if style.formality > .7 else "See you later."
        elif meaning.intent == Intent.FEELING:
            feeling = meaning.emotion or "uncertain"
            text = f"I feel {feeling}" + (f" about {topic}." if topic else ".")
        else:
            text = detail or "I am not sure how to explain what I mean."
        if style.warmth > .75 and meaning.intent in (Intent.GREETING, Intent.THANKS):
            text = text.rstrip(".") + ", my friend."
        return text

    def interpret(self, text: str) -> MeaningFrame:
        """Recognise common phrase patterns; unknown wording stays uncertain."""
        was_question = text.strip().endswith("?")
        cleaned = re.sub(r"[^a-z0-9\s']", " ", text.lower()).strip()
        if not cleaned:
            return MeaningFrame(Intent.UNKNOWN)
        for intent, phrases in self._patterns:
            if any(cleaned == phrase or cleaned.startswith(phrase + " ") for phrase in phrases):
                return MeaningFrame(intent, detail=text.strip())
        if cleaned.startswith(("please ", "could you ", "can you ", "would you ", "might you ")):
            match = re.search(r"help me(?: with)? (.+)", cleaned)
            topic = match.group(1).rstrip("?. ") if match else cleaned
            return MeaningFrame(Intent.REQUEST, topic=topic, detail=text.strip())
        if was_question or cleaned.startswith(("what ", "where ", "when ", "why ", "how ", "who ", "do you ", "are you ", "would you ")):
            patterns = (
                r"what do you think about (.+)",
                r"what happened to (.+)",
                r"where is (.+)",
                r"where did (.+)",
                r"when did (.+)",
                r"why did (.+)",
                r"how is (.+)",
            )
            topic = ""
            for pattern in patterns:
                match = re.search(pattern, cleaned.rstrip("?"))
                if match:
                    topic = match.group(1)
                    break
            if not topic:
                words = cleaned.rstrip("?").split()
                topic = " ".join(words[1:]) if len(words) > 1 else ""
            return MeaningFrame(Intent.QUESTION, topic=topic, detail=text.strip())
        feeling_match = re.search(
            r"i feel (afraid|happy|sad|worried|excited|angry|hopeful|tired)(?: about (.+))?",
            cleaned,
        )
        if feeling_match:
            return MeaningFrame(
                Intent.FEELING, topic=feeling_match.group(2) or "",
                emotion=feeling_match.group(1), detail=text.strip(),
            )
        if any(word in cleaned.split() for word in ("feel", "afraid", "happy", "sad", "worried", "excited")):
            return MeaningFrame(Intent.FEELING, detail=text.strip())
        if cleaned.startswith(("i think ", "i believe ", "the ", "we ", "it ")):
            return MeaningFrame(Intent.CLAIM, detail=text.strip())
        return MeaningFrame(Intent.UNKNOWN, detail=text.strip())
