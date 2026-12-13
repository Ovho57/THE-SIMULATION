"""Connect dialogue, personal memory, social style and overhead text bubbles."""
from dataclasses import dataclass, field
import re

from ai.dialogue import DialogueManager
from ai.language import Intent, LanguageStyle, MeaningFrame, Utterance
from ai.text_bubbles import TextBubble, TextBubbleManager
from ai.agent import CitizenAgent
from ai.language_culture import LanguageCommunity


@dataclass
class CommunicationSystem:
    dialogue: DialogueManager = field(default_factory=DialogueManager)
    bubbles: TextBubbleManager = field(default_factory=TextBubbleManager)
    communities: dict[str, LanguageCommunity] = field(default_factory=dict)
    citizen_communities: dict[str, str] = field(default_factory=dict)

    def register_community(self, community_id: str) -> LanguageCommunity:
        if not community_id.strip():
            raise ValueError("Community ID cannot be empty.")
        return self.communities.setdefault(community_id, LanguageCommunity(community_id))

    def register_citizen(self, citizen_id: str, community_id: str) -> None:
        if not citizen_id.strip():
            raise ValueError("Citizen ID cannot be empty.")
        if community_id not in self.communities:
            self.register_community(community_id)
        self.citizen_communities[citizen_id] = community_id

    def teach_word(self, teacher: CitizenAgent, learner: CitizenAgent,
                   word: str, meaning: str, example: str,
                   world_time: int = 0, confidence: float | None = None):
        """Teach a word explicitly; learner trust modestly affects confidence."""
        self._validate_pair(teacher, learner)
        if confidence is None:
            trust = learner.social.relationship(teacher.citizen_id).trust
            confidence = max(0.1, min(0.9, 0.5 + trust * 0.25))
        learned = learner.lexicon.learn(
            word, meaning, example, teacher.citizen_id, confidence
        )
        teacher.remember(
            f"Taught {learner.name} the word '{word}'.",
            ("language", "teaching", "culture"), 0.0, world_time, "teaching",
        )
        learner.remember(
            f"{teacher.name} taught me '{word}': {meaning}.",
            ("language", "learning", "culture"), 0.0, world_time, "learning",
        )
        return learned

    def send(self, speaker: CitizenAgent, listener: CitizenAgent,
             meaning: MeaningFrame, world_time: int,
             style: LanguageStyle | None = None) -> tuple[Utterance, TextBubble]:
        self._validate_pair(speaker, listener)
        style = style or self._style_for(speaker, listener)
        utterance = self.dialogue.speak(
            speaker.citizen_id, listener.citizen_id, meaning, world_time, style
        )
        community_id = self.citizen_communities.get(speaker.citizen_id)
        community = self.communities.get(community_id) if community_id else None
        if community is not None:
            utterance = Utterance(
                utterance.speaker_id, utterance.listener_id,
                community.express(utterance.text), utterance.meaning, utterance.world_time,
            )
            self.dialogue.history[-1] = utterance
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
        incoming_text = original.text
        speaker_community_id = self.citizen_communities.get(speaker.citizen_id)
        speaker_community = self.communities.get(speaker_community_id) if speaker_community_id else None
        standard_text = speaker_community.interpret(incoming_text) if speaker_community else None
        if standard_text is not None:
            incoming_text = standard_text
        else:
            incoming_text = listener.lexicon.interpret_text(incoming_text)
        interpreted_message = Utterance(
            original.speaker_id, original.listener_id, incoming_text,
            original.meaning, original.world_time,
        )
        if self.dialogue.history and self.dialogue.history[-1] == original:
            self.dialogue.history[-1] = interpreted_message
        response = self.dialogue.receive(listener.citizen_id, interpreted_message, world_time)
        remembered = self._answer_from_memory(listener, interpreted_message)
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
        listener_community_id = self.citizen_communities.get(listener.citizen_id)
        listener_community = self.communities.get(listener_community_id) if listener_community_id else None
        if listener_community is not None:
            response = Utterance(
                response.speaker_id, response.listener_id,
                listener_community.express(response.text), response.meaning, response.world_time,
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
