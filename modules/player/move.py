from modules.cards.card import Card
from modules.player.action import Action

class Move( Action ):
    """
    A move is an action the player takes. This is primarily used to track how many actions it took  to
    finish the game or to undo a move
    """

    cards: list[ Card ]
    foundation_from: int
    foundation_from_index: int

    foundation_to: int
    foundation_to_index: int

    def __init__( self, cards: list[ Card ], foundation_from: int, foundation_from_index: int, foundation_to: int, foundation_to_index: int ):
        self.cards = cards
        self.foundation_from = foundation_from
        self.foundation_from_index = foundation_from_index
        self.foundation_to = foundation_to
        self.foundation_to_index = foundation_to_index

    def __str__( self ) -> str:
        return f"Move( { self.cards[ 0 ].number }, from: { self.foundation_from }, index: { self.foundation_from_index }, to: { self.foundation_to }, index: { self.foundation_to_index } )"