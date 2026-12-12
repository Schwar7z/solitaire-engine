from modules.cards.card import Card


class Action():
    """
    An action is something a player did. This is usually used as a way to undo and redo things.
    """
    cards: list[ Card ]
    foundation_from: int
    foundation_from_index: int

    foundation_to: int
    foundation_to_index: int

    def __init__( self ):
        self.cards = []

        self.foundation_from = -1
        self.foundation_from_index = -1
        self.foundation_to = -1
        self.foundation_to_index = -1