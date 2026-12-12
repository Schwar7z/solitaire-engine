from modules.games.game_mode import GameMode
from modules.cards.card_deck import Deck
from modules.cards.card_suites import CardSuite
from modules.interface.board import Board
from modules.cards.card import Card

class SpiderSolitaire( GameMode ):

    complete_set_templates: dict[ CardSuite, Deck ] 

    def __init__( self, difficulty: int = 2 ):

        # Assume medium difficulty.
        deck = Deck()
        deck.generate( suites = [ CardSuite.SPADES, CardSuite.HEARTS ], count = 4 )

        # Generate what a finished set looks like, and generate accounting for difficulties
        # For now, just do medium
        self.complete_set_templates = dict()
        
        for suite in [ CardSuite.SPADES, CardSuite.HEARTS ]:
            template = Deck()
            template.generate( [ suite ] )
            # reverse since ace is on "top" of the template
            template._deck.reverse()
            self.complete_set_templates[ suite ] = template

        # We should now have 26 * 2 + 26 * 2 cards.
        if deck.size() != 104:
            raise Exception( "Not enough cards generated!" )

        # Initiate this with 8 wells and 10 foundations
        super().__init__( 1, 8, 10, [ 6, 6, 6, 6, 5, 5, 5, 5, 5, 5 ], deck )

    def deal_cards( self, current_board: Board ) -> None:
        # In order to deal cards in Spider, you just take from the reserve
        # deck and add it onto the foundations left to right
        for foundation in current_board.foundations:
            new_card: list[ Card ] | None = current_board.reserve_deck.take()
            if new_card is None:
                return
            
            foundation.add( new_card[ 0 ] )

    def undo_deal( self, current_board: Board ) -> None:
        for foundation_index in range( len( current_board.foundations ) - 1, -1, -1 ):
            # Take the last card off and move it to the reserve, starting from
            # the last foundation
            top_card: list[ Card ] | None = current_board.foundations[ foundation_index ].take()
            if top_card is None:
                return
            current_board.reserve_deck.add( top_card[ 0] )

    def check_for_finished_set( self, foundation: Deck ) -> bool:
        """
        Check for a finished set of cards

        :returns bool: Whether or not there's a finished set at the top of this deck.
        """
        # Basically, an ace is always going to be on top, so see if the cardsuite and values
        # progress as you make your way up the stack.

        # Visually last card on the bottom ( but top of deck technically ) is the ace.
        bottom_card_on_foundation = foundation.peek()
        if bottom_card_on_foundation is None:
            return False

        if bottom_card_on_foundation.number != 1:
            return False
        
        template_to_check: Deck = self.complete_set_templates[ bottom_card_on_foundation.suite ]

        # Make sure we have enough cards to consider a win.
        if foundation.size() < template_to_check.size():
            return False

        # And then rollup the foundation checking the cards
        starting_check_index = foundation.size() - 1
        for card_index in range( template_to_check.size() ):
            card_in_foundation = foundation.get_card_at_index( starting_check_index - card_index )
            card_in_template = template_to_check.get_card_at_index( 13 - ( card_index + 1 ) )

            if card_in_foundation != card_in_template:
                return False

        # Nice!
        return True

    def check_win( self, current_board: Board ) -> bool:
        for foundation in current_board.foundations:
            if foundation.size() > 0:
                return False

        if current_board.reserve_deck.size() > 0:
            return False

        for well in current_board.wells:
            if well.size() != 13:
                return False

        # Winner!
        return True