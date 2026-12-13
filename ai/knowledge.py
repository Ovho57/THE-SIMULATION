"""Small, auditable system for social transmission of uncertain claims.

A claim is information held by a citizen, not guaranteed truth. Recipients
weight a transmission using their own relationship trust and avoid counting
the same speaker repeatedly as fresh evidence.
"""
from dataclasses import dataclass
from math import isfinite


@dataclass
class SharedClaim:
    claim_id: str
    proposition: str
    confidence: float
    evidence_count: int = 1
    source_ids: tuple[str, ...] = ()
    last_updated: int = 0

    def __post_init__(self):
        if not self.claim_id.strip() or not self.proposition.strip():
            raise ValueError("Claim ID and proposition cannot be empty.")
        if not isfinite(self.confidence) or not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Claim confidence must be finite and between 0 and 1.")
        if self.evidence_count < 0 or self.last_updated < 0:
            raise ValueError("Evidence count and update time cannot be negative.")
        if len(set(self.source_ids)) != len(self.source_ids):
            raise ValueError("Claim source IDs must be unique.")


class KnowledgeStore:
    """Per-citizen store; sharing never makes a claim objectively true."""

    def __init__(self):
        self.claims: dict[str, SharedClaim] = {}

    def add_claim(self, claim_id: str, proposition: str, confidence: float,
                  author_id: str, world_time: int = 0) -> SharedClaim:
        if claim_id in self.claims:
            raise ValueError(f"Claim already exists: {claim_id}")
        if not author_id.strip():
            raise ValueError("Author ID cannot be empty.")
        claim = SharedClaim(claim_id, proposition, confidence, 1,
                            (author_id,), world_time)
        self.claims[claim_id] = claim
        return claim

    def receive(self, incoming: SharedClaim, speaker_id: str, trust: float,
                world_time: int = 0, learning_rate: float = 0.25) -> SharedClaim:
        """Accept a claim once per speaker, weighting confidence by personal trust."""
        if not speaker_id.strip():
            raise ValueError("Speaker ID cannot be empty.")
        if not -1.0 <= trust <= 1.0:
            raise ValueError("Trust must be between -1 and 1.")
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        if not 0.0 < learning_rate <= 1.0:
            raise ValueError("Learning rate must be in (0, 1].")
        existing = self.claims.get(incoming.claim_id)
        if existing is not None and existing.proposition != incoming.proposition:
            raise ValueError("A claim ID cannot refer to different propositions.")
        incoming_sources = tuple(dict.fromkeys(incoming.source_ids + (speaker_id,)))
        if existing is not None:
            new_sources = tuple(source for source in incoming_sources
                                if source not in existing.source_ids)
            if not new_sources:
                return existing
        else:
            new_sources = incoming_sources

        # Trust changes how strongly the recipient moves toward the speaker's
        # confidence; it never turns testimony into certainty.
        credibility = max(0.1, min(0.9, 0.5 + 0.4 * trust))
        weighted_confidence = max(
            0.0,
            min(1.0, 0.5 + (incoming.confidence - 0.5) * (2.0 * credibility)),
        )
        if existing is None:
            received = SharedClaim(
                incoming.claim_id, incoming.proposition, weighted_confidence,
                max(1, len(new_sources)), incoming_sources, world_time
            )
            self.claims[incoming.claim_id] = received
            return received

        existing.confidence += learning_rate * (weighted_confidence - existing.confidence)
        existing.confidence = max(0.0, min(1.0, existing.confidence))
        existing.evidence_count += len(new_sources)
        existing.source_ids = tuple(dict.fromkeys(existing.source_ids + new_sources))
        existing.last_updated = max(existing.last_updated, world_time)
        return existing

    def get(self, claim_id: str) -> SharedClaim:
        if claim_id not in self.claims:
            raise KeyError(f"Unknown claim: {claim_id}")
        return self.claims[claim_id]

    def status(self) -> dict:
        return {
            claim_id: {
                "proposition": claim.proposition,
                "confidence": round(claim.confidence, 3),
                "evidence_count": claim.evidence_count,
                "source_ids": claim.source_ids,
                "last_updated": claim.last_updated,
            }
            for claim_id, claim in self.claims.items()
        }
