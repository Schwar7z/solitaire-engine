import unittest

from modules.cards.card_deck import Deck
from modules.cards.card_suites import CardSuite
from modules.cards.card import Card

from modules.games.spider import SpiderSolitaire

class TestGameModeFunctionality( unittest.TestCase ):

    def test_finding_completed_stacks_works( self ):
        # Make a deck that has garbage and then an actual set.
        game = SpiderSolitaire()

        d = Deck()
        d.generate( [ CardSuite.HEARTS ] )

        d._deck.reverse()

        bogus_card = Card( 3, CardSuite.SPADES )
        d._deck.insert( 0, bogus_card )

        self.assertEqual( d.size(), 14 )

        # Ace should be on the very bottom of the stack K->A
        self.assertEqual( d.peek(), Card( 1, CardSuite.HEARTS ) )

        # Cards are in order. Check for a success
        self.assertEqual( game.check_for_finished_set( d ), True )

    def can_get_index_of_completed_set( self ):
        # Make a deck that has garbage and then an actual set.
        game = SpiderSolitaire()

        d = Deck()
        d.generate( [ CardSuite.HEARTS ] )

        d._deck.reverse()

        bogus_card = Card( 3, CardSuite.SPADES )
        d._deck.insert( 0, bogus_card )

        self.assertEqual( d.size(), 14 )

        # Ace should be on the very bottom of the stack K->A
        self.assertEqual( d.peek(), Card( 1, CardSuite.HEARTS ) )

        # Cards are in order. Check for a success
        self.assertEqual( game.check_for_finished_set( d ), True )

if __name__ == "__main__":
    unittest.main()