from modules.games.game_mode import GameMode
from modules.cards.card_deck import Deck

class KlondikeSolitaire( GameMode ):

    def __init__( self ):

        # Assume medium difficulty.
        deck = Deck()
        deck.generate()

        if deck.size() != 52:
            raise Exception( "Not enough cards generated!" )

        # Initiate this with 4 wells and 7 foundations
        super().__init__( 2, 4, 7, [ 1, 2, 3, 4, 5, 6, 7 ], deck )