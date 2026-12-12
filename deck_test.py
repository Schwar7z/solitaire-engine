import unittest

from modules.cards.card_deck import Deck
from modules.cards.card_suites import CardSuite
from modules.cards.card import Card

from modules.games.spider import SpiderSolitaire

class TestDeckFunctionality( unittest.TestCase ):

    def test_decks_get_made_properly( self ):
        deck = Deck()
        deck.generate()

        # A normal deck should have 56 cards
        self.assertEqual( deck.size(), 52, "Card deck should have 56 cards" )

    def test_taking_removes_cards( self ):
        deck = Deck()
        deck.generate()
        deck.take()

        self.assertEqual( deck.size(), 51, "Taking a card should have removed a card." )

    def test_peeking_does_not_remove_cards( self ):
        deck = Deck()
        deck.generate()

        deck.peek()

        self.assertEqual( deck.size(), 52, "Peeking should not remove cards." )

    def test_cards_not_shuffled_initially( self ):
        deck: Deck = Deck()
        deck.generate( suites=[ CardSuite.SPADES ] )
    
        self.assertEqual( deck.size(), 13 )
        card = deck.take()
        self.assertNotEqual( card, None )
        if card is None:
            return
        
        self.assertEqual( deck.size(), 12 )

        self.assertEqual( card[ 0 ].number, 13 )
        self.assertEqual( card[ 0 ].suite, CardSuite.SPADES)

    def test_shuffle_disrupts_deck( self ):
        unshuffled_deck = Deck()
        unshuffled_deck.generate()
        
        shuffled_deck = Deck()
        shuffled_deck.generate()

        shuffled_deck.shuffle()

        self.assertNotEqual( unshuffled_deck, shuffled_deck, "Decks should not line up" )

    def test_can_mulitply_cards_generated( self ):
        deck = Deck()
        deck.generate( suites=[ CardSuite.SPADES, CardSuite.HEARTS ], count = 2 )

        # If we want to have a full deck with two suites, we'd do two suites and set count to 2
        self.assertEqual( deck.size(), 52 )

        # Really make sure.
        for card in deck.to_iterable():
            self.assertNotEqual( card.suite, CardSuite.DIAMONDS )
            self.assertNotEqual( card.suite, CardSuite.CLUBS )

    def test_inserting_card_puts_it_in_correct_position( self ):
        deck = Deck()

        # Generate a single suite.
        deck.generate( suites=[ CardSuite.HEARTS ] )

        self.assertEqual( deck.size(), 13, "Generating one suite should only have 13 cards" )

        # The ol' ace of spades
        new_card: Card = Card( 1, CardSuite.SPADES ) 
        deck.add( new_card )

        self.assertEqual( deck.size(), 14, "Adding a card should increase the amount of cards" )

        # This card should now be on top
        self.assertEqual( new_card, deck.peek(), "Card should be on top, i.e. the last element in the list" )

    def test_no_repeating_memory_spots_simple( self ):
        deck = Deck()

        # Basically, the problem with Python is when you try to instantiate a bunch of class things,
        # they get shared between the instances. If you updated something you believe is a separate instance,
        # you'll find that other things also get updated. This happens in this program when we 
        # set a card to be visible, it'll update every card that matches it's number and suite.

        # Basically just get all cards, and make sure no IDs are the same
        deck.generate()

        all_ids = []
        for card in deck.to_iterable():
            self.assertNotIn( id( card ), all_ids )

            all_ids.append( id( card ) )

    def test_no_repeating_memory_in_complex_deck_creation( self ):
        # See if this issue happens when we create a custom deck with two of the same Suites.

        deck = Deck()

        deck.generate( count=2 )
        
        all_ids = []
        for card in deck.to_iterable():
            self.assertNotIn( id( card ), all_ids )
            all_ids.append( id( card ) )        

    def test_no_repeating_memory_in_simple_game_creation( self ):
        # See if this issue happens when we create a custom deck with two of the same Suites.

        # Now generate a spider game, since this is where I'm seeing the issue
        game = SpiderSolitaire()
        all_ids = []

        # Get the deck from this game
        spider_deck = game.get_deck()

        all_ids.clear()
        for card in spider_deck.to_iterable():
            self.assertNotIn( id( card ), all_ids )
            all_ids.append( id( card ) )        

if __name__ == "__main__":
    unittest.main()