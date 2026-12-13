"""Turn-taking and listener response for simple citizen conversations."""
from dataclasses import dataclass, field
from ai.language import Intent, LanguageEngine, LanguageStyle, MeaningFrame, Utterance


@dataclass
class DialogueManager:
    language: LanguageEngine = field(default_factory=LanguageEngine)
    history: list[Utterance] = field(default_factory=list)
    max_history: int = 100
    conversation_context: dict[tuple[str, str], str] = field(default_factory=dict)

    def __post_init__(self):
        if self.max_history < 1:
            raise ValueError("max_history must be at least one.")

    def speak(self, speaker_id: str, listener_id: str, meaning: MeaningFrame,
              world_time: int = 0, style: LanguageStyle | None = None) -> Utterance:
        utterance = Utterance(
            speaker_id, listener_id, self.language.generate(meaning, style),
            meaning, world_time
        )
        self._store(utterance)
        return utterance

    def receive(self, listener_id: str, utterance: Utterance,
                world_time: int = 0) -> Utterance:
        """Interpret a message and produce a basic context-aware next turn."""
        interpreted = self.language.interpret(utterance.text)
        pair = tuple(sorted((listener_id, utterance.speaker_id)))
        if utterance.meaning.intent == Intent.CLAIM and utterance.meaning.detail:
            self.conversation_context[pair] = utterance.meaning.detail
        response_meaning = self._response_to(interpreted, self.conversation_context.get(pair, ""))
        response = Utterance(
            listener_id, utterance.speaker_id,
            self.language.generate(response_meaning), response_meaning, world_time
        )
        if not self.history or self.history[-1] != utterance:
            self._store(utterance)
        self._store(response)
        return response

    @staticmethod
    def _response_to(meaning: MeaningFrame, context: str = "") -> MeaningFrame:
        if meaning.intent == Intent.GREETING:
            return MeaningFrame(Intent.GREETING)
        if meaning.intent == Intent.QUESTION:
            if context:
                return MeaningFrame(Intent.CLAIM, detail=f"I was referring to this: {context}")
            return MeaningFrame(Intent.CLAIM, detail="I heard your question, but I do not know the answer yet.")
        if meaning.intent == Intent.REQUEST:
            return MeaningFrame(Intent.CLAIM, detail="I understand that you are asking for help.")
        if meaning.intent == Intent.THANKS:
            return MeaningFrame(Intent.CLAIM, detail="You are welcome.")
        if meaning.intent == Intent.APOLOGY:
            return MeaningFrame(Intent.CLAIM, detail="I hear you.")
        if meaning.intent == Intent.DISAGREEMENT:
            return MeaningFrame(Intent.QUESTION, topic="which part you disagree with")
        if meaning.intent == Intent.FAREWELL:
            return MeaningFrame(Intent.FAREWELL)
        if meaning.intent == Intent.FEELING:
            return MeaningFrame(Intent.QUESTION, topic="what is making you feel that way")
        if meaning.intent == Intent.CLAIM:
            return MeaningFrame(Intent.QUESTION, topic="what makes you think that")
        return MeaningFrame(Intent.QUESTION, topic="what you mean")

    def _store(self, utterance: Utterance) -> None:
        self.history.append(utterance)
        if len(self.history) > self.max_history:
            del self.history[:-self.max_history]

    def conversation_between(self, first_id: str, second_id: str) -> tuple[Utterance, ...]:
        return tuple(
            item for item in self.history
            if {item.speaker_id, item.listener_id} == {first_id, second_id}
        )
