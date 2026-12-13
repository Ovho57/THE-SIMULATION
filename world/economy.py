"""Resource-conserving settlement market clearing."""
from world.models import Resource

BASE_PRICES = {
    Resource.GRAIN: 1.0, Resource.TIMBER: 1.8, Resource.STONE: 2.0,
    Resource.IRON: 3.0, Resource.LIVESTOCK: 4.0, Resource.WOOL: 1.5,
    Resource.HERBS: 2.2,
}


def settlement_reserve(settlement, resource):
    """Minimum stock a settlement tries to retain before exporting."""
    if resource == Resource.GRAIN:
        return max(2.0, settlement.population * 0.8)
    if resource == Resource.TIMBER:
        return 2.0 + settlement.workshops * 2.0
    if resource == Resource.IRON:
        return 0.5 if settlement.workshops else 0.0
    if resource == Resource.LIVESTOCK:
        return 1.0
    if resource == Resource.HERBS:
        return 0.5
    if resource == Resource.WOOL:
        return 0.25
    return 0.0


def clear_market(world, world_hour):
    """Match settlement surpluses to deficits; every transfer has a coin payment."""
    events = []
    settlements = sorted(world.settlements.values(), key=lambda item: item.settlement_id)
    for resource, base_price in BASE_PRICES.items():
        sellers = [[s, max(0.0, s.stock(resource) - settlement_reserve(s, resource))]
                   for s in settlements]
        buyers = [[s, max(0.0, settlement_reserve(s, resource) - s.stock(resource))]
                  for s in settlements]
        for buyer, deficit in buyers:
            for seller_row in sellers:
                seller, surplus = seller_row
                if buyer is seller or deficit <= 0 or surplus <= 0:
                    continue
                affordable = buyer.stock(Resource.COIN) / base_price
                amount = round(min(2.0, deficit, surplus, affordable), 3)
                if amount <= 0:
                    continue
                payment = round(amount * base_price, 3)
                seller.change_stock(resource, -amount)
                buyer.change_stock(resource, amount)
                buyer.change_stock(Resource.COIN, -payment)
                seller.change_stock(Resource.COIN, payment)
                deficit = round(deficit - amount, 3)
                seller_row[1] = round(surplus - amount, 3)
                events.append((world_hour, "market_trade",
                               f"{buyer.name} bought {amount:.3f} {resource.value} "
                               f"from {seller.name} for {payment:.3f} coin.", buyer.settlement_id))
    return events
