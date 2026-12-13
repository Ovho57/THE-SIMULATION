"""Connect dialogue, citizen memory/social state and overhead text bubbles."""
from dataclasses import dataclass, field

from ai.dialogue import DialogueManager
from ai.language import LanguageStyle, MeaningFrame, Utterance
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
        response = self.dialogue.receive(listener.citizen_id, original, world_time)
        if style is not None:
            # Re-express the same interpreted meaning in the listener's own style.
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
