"""Need urgency and simple time-based need dynamics."""
from ai.models import NeedState, NeedType


def most_urgent_need(needs: NeedState) -> NeedType:
    return max(NeedType,key=needs.urgency)


def decay_needs(needs: NeedState,elapsed_hours: float):
    """Starter simulation rates, not claims about real human biology."""
    if elapsed_hours<0: raise ValueError("Elapsed time cannot be negative.")
    rates={NeedType.FOOD:-2.0,NeedType.REST:-2.5,NeedType.THIRST:-1.6,
           NeedType.SOCIAL:-.5,NeedType.PURPOSE:-.25}
    for need,rate in rates.items(): needs.change(need,rate*elapsed_hours)
