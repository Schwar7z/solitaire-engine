from enum import Enum

class CardSuite( Enum ):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♧"
    SPADES = "♤"

    def to_int( self ) -> int:
        if self == CardSuite.HEARTS:
            return 1
        elif self == CardSuite.CLUBS:
            return 2
        elif self == CardSuite.DIAMONDS:
            return 3
        elif self == CardSuite.SPADES:
            return 4

        return 0

    @classmethod
    def from_int( cls, num: int ) -> CardSuite:
        if num == 1:
            return CardSuite.HEARTS
        elif num == 2:
            return CardSuite.CLUBS
        elif num == 3:
            return CardSuite.DIAMONDS
        elif num == 4:
            return CardSuite.SPADES

        return CardSuite.HEARTS