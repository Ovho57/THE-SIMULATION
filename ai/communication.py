"""Connect dialogue, personal memory, social style and overhead text bubbles."""
from dataclasses import dataclass, field
import re

from ai.dialogue import DialogueManager
from ai.language import Intent, LanguageStyle, MeaningFrame, Utterance
from ai.text_bubbles import TextBubble, TextBubbleManager
from ai.agent import CitizenAgent


@dataclass
class CommunicationSystem:
    dialogue: DialogueManager = field(default_factory=DialogueManager)
    bubbles: TextBubbleManager = field(default_factory=TextBubbleManager)

    def send(self, speaker: CitizenAgent, listener: CitizenAgent,
             meaning: MeaningFrame, world_time: int,
             style: LanguageStyle | None = None) -> tuple[Utterance, TextBubble]:
        self._validate_pair(speaker, listener)
        style = style or self._style_for(speaker, listener)
        utterance = self.dialogue.speak(
            speaker.citizen_id, listener.citizen_id, meaning, world_time, style
        )
        self._record(speaker, listener, utterance, world_time)
        bubble = self.bubbles.show(
            f"{speaker.citizen_id}:{world_time}:{len(self.dialogue.history)}",
            speaker.citizen_id, utterance.text, world_time,
        )
        return utterance, bubble

    def reply(self, listener: CitizenAgent, original: Utterance,
              speaker: CitizenAgent, world_time: int,
              style: LanguageStyle | None = None) -> tuple[Utterance, TextBubble]:
        self._validate_pair(listener, speaker)
        if original.listener_id != listener.citizen_id or original.speaker_id != speaker.citizen_id:
            raise ValueError("The supplied citizens do not match the original message.")
        style = style or self._style_for(listener, speaker)
        response = self.dialogue.receive(listener.citizen_id, original, world_time)
        remembered = self._answer_from_memory(listener, original)
        if remembered is not None:
            response = Utterance(
                listener.citizen_id, speaker.citizen_id,
                self.dialogue.language.generate(remembered, style),
                remembered, world_time,
            )
        else:
            response = Utterance(
                response.speaker_id, response.listener_id,
                self.dialogue.language.generate(response.meaning, style),
                response.meaning, world_time,
            )
        self.dialogue.history[-1] = response
        self._record(listener, speaker, response, world_time)
        bubble = self.bubbles.show(
            f"{listener.citizen_id}:{world_time}:{len(self.dialogue.history)}",
            listener.citizen_id, response.text, world_time,
        )
        return response, bubble

    def converse(self, first: CitizenAgent, second: CitizenAgent,
                 opening: MeaningFrame, world_time: int, turns: int = 4):
        """Exchange a bounded multi-turn conversation and return its transcript."""
        self._validate_pair(first, second)
        if turns < 2 or turns > 8:
            raise ValueError("Conversation turns must be between two and eight.")
        utterance, _ = self.send(first, second, opening, world_time)
        transcript = [utterance]
        speaker, listener = first, second
        for turn in range(1, turns):
            response, _ = self.reply(listener, utterance, speaker, world_time + turn)
            transcript.append(response)
            utterance = response
            speaker, listener = listener, speaker
        return tuple(transcript)

    @staticmethod
    def _style_for(speaker: CitizenAgent, listener: CitizenAgent) -> LanguageStyle:
        """Derive expression from personality, temporary state and this relationship."""
        relation = speaker.social.relationship(listener.citizen_id)
        clamp = lambda value: max(0.0, min(1.0, value))
        return LanguageStyle(
            formality=clamp(
                0.2 + speaker.personality.patience * 0.25
                + speaker.personality.diligence * 0.2
                + (1 - speaker.personality.sociability) * 0.2
            ),
            warmth=clamp(
                0.12 + speaker.personality.empathy * 0.42
                + speaker.personality.sociability * 0.25
                + speaker.emotions.happiness * 0.12
                - speaker.emotions.stress * 0.18
                + relation.trust * 0.08 + relation.familiarity * 0.08
            ),
            directness=clamp(
                0.15 + speaker.personality.diligence * 0.25
                + (1 - speaker.personality.caution) * 0.25
                + speaker.emotions.confidence * 0.3
            ),
        )

    def _answer_from_memory(self, listener: CitizenAgent,
                            original: Utterance) -> MeaningFrame | None:
        """Answer a question only when a relevant personal episode is actually stored."""
        interpreted = self.dialogue.language.interpret(original.text)
        if interpreted.intent != Intent.QUESTION:
            return None
        stop_words = {
            "what", "where", "when", "why", "who", "how", "do", "does",
            "did", "is", "are", "was", "were", "you", "your", "the", "a",
            "an", "i", "we", "to", "of", "about", "and", "or", "in", "on",
            "it", "think", "tell", "me", "can", "could",
        }
        terms = set(re.findall(r"[a-z]{3,}", original.text.casefold())) - stop_words
        if not terms:
            return None
        best = None
        best_score = 0
        for entry in listener.memory.recent(limit=50):
            if "communication" in entry.tags:
                continue
            searchable = set(re.findall(
                r"[a-z]{3,}", (entry.description + " " + " ".join(entry.tags)).casefold()
            ))
            score = len(terms & searchable)
            if score > best_score:
                best, best_score = entry, score
        if best is None:
            return None
        return MeaningFrame(Intent.CLAIM, detail=f"I remember this: {best.description}")

    @staticmethod
    def _validate_pair(first: CitizenAgent, second: CitizenAgent) -> None:
        if first.citizen_id == second.citizen_id:
            raise ValueError("A citizen cannot communicate with itself.")

    @staticmethod
    def _record(sender: CitizenAgent, receiver: CitizenAgent,
                utterance: Utterance, world_time: int) -> None:
        sender.remember(
            f"I told {receiver.name}: {utterance.text}",
            ("communication", "sent_message"), 0.0, world_time, "sent",
        )
        receiver.remember(
            f"{sender.name} told me: {utterance.text}",
            ("communication", "received_message"), 0.0, world_time, "received",
        )
        sender.social.relationship(receiver.citizen_id)
        receiver.social.relationship(sender.citizen_id)
