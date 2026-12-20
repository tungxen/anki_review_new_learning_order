"""Show review cards, then new cards, then learning cards."""

from anki.scheduler.v3 import QueuedCards, Scheduler


_anki_get_queued_cards = Scheduler.get_queued_cards


def get_queued_cards_in_preferred_order(
    self: Scheduler,
    *,
    fetch_limit: int = 1,
    intraday_learning_only: bool = False,
) -> QueuedCards:
    queued = _anki_get_queued_cards(
        self,
        fetch_limit=fetch_limit,
        intraday_learning_only=intraday_learning_only,
    )

    # Anki uses this flag for a learning-only check. Keep that result intact.
    if intraday_learning_only:
        return queued

    # Fetch all cards available in this session so a learning card at the
    # front of Anki's queue cannot hide review or new cards behind it.
    total = queued.review_count + queued.new_count + queued.learning_count
    if total > len(queued.cards):
        queued = _anki_get_queued_cards(
            self,
            fetch_limit=total,
            intraday_learning_only=False,
        )

    priority = {
        QueuedCards.REVIEW: 0,
        QueuedCards.NEW: 1,
        QueuedCards.LEARNING: 2,
    }
    ordered_cards = sorted(queued.cards, key=lambda card: priority.get(card.queue, 3))

    result = QueuedCards(
        new_count=queued.new_count,
        learning_count=queued.learning_count,
        review_count=queued.review_count,
    )
    for card in ordered_cards:
        result.cards.add().CopyFrom(card)

    return result


Scheduler.get_queued_cards = get_queued_cards_in_preferred_order
