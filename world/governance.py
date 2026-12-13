"""Small autonomous house governance with accountable resource flows."""
from world.models import Resource


def run_governance(world, world_hour):
    events = []
    for house in sorted(world.houses.values(), key=lambda item: item.house_id):
        seat = world.settlements[house.seat_settlement_id]
        population = max(1, seat.population)
        # A modest levy is collected only from coin actually held at the seat.
        levy = round(min(seat.stock(Resource.COIN), seat.stock(Resource.COIN) * 0.015), 3)
        if levy:
            seat.change_stock(Resource.COIN, -levy)
            house.treasury = round(house.treasury + levy, 3)
            events.append((world_hour, "taxation",
                           f"{house.name} collected {levy:.3f} coin in its seat.", seat.settlement_id))

        food_reserve = population * 0.8
        if seat.stock(Resource.GRAIN) < food_reserve and house.treasury >= 2.0:
            donors = sorted(
                (s for s in world.settlements.values()
                 if s.settlement_id != seat.settlement_id
                 and s.stock(Resource.GRAIN) > s.population * 1.2),
                key=lambda s: (-s.stock(Resource.GRAIN), s.settlement_id),
            )
            if donors:
                donor = donors[0]
                amount = round(min(2.0, donor.stock(Resource.GRAIN) - donor.population * 1.2), 3)
                if amount > 0:
                    donor.change_stock(Resource.GRAIN, -amount)
                    seat.change_stock(Resource.GRAIN, amount)
                    house.treasury = round(house.treasury - 2.0, 3)
                    house.loyalty = min(1.0, house.loyalty + 0.015)
                    events.append((world_hour, "house_relief",
                                   f"{house.name} funded {amount:.3f} grain relief from "
                                   f"{donor.name} to {seat.name}.", seat.settlement_id))
        elif seat.stock(Resource.GRAIN) < population * 0.35:
            house.loyalty = max(0.0, house.loyalty - 0.012)
            events.append((world_hour, "political_unrest",
                           f"Food scarcity weakened confidence in {house.name} at {seat.name}.",
                           seat.settlement_id))
        else:
            house.loyalty = min(1.0, house.loyalty + 0.002)
        # Influence follows accumulated legitimacy and resources, not a free score.
        treasury_factor = min(1.0, house.treasury / 250.0)
        house.influence = max(0.0, min(1.0, house.influence * 0.98
                                      + house.loyalty * 0.012
                                      + treasury_factor * 0.008))
    houses = sorted(world.houses.values(), key=lambda item: item.house_id)
    for index, first in enumerate(houses):
        for second in houses[index + 1:]:
            gap = abs(first.influence - second.influence)
            if gap > 0.3:
                first.rivals.add(second.house_id)
                second.rivals.add(first.house_id)
                first.allies.discard(second.house_id)
                second.allies.discard(first.house_id)
            elif gap < 0.08 and min(first.loyalty, second.loyalty) > 0.55:
                first.allies.add(second.house_id)
                second.allies.add(first.house_id)
                first.rivals.discard(second.house_id)
                second.rivals.discard(first.house_id)
    return events
