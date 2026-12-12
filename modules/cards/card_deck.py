from modules.cards.card import Card
from modules.cards.card_suites import CardSuite

import random

class Deck():
    """
    Represents a deck of cards. When instantiated, it will contain an unshuffled deck that can be
    interacted with using class details.
    """

    def __init__( self, from_deck: list[ Card ] | None = None ):
        self._deck: list[ Card ] = []

        if from_deck is not None:
            self._deck = from_deck

    def generate( self, suites: list[ CardSuite ] = [ CardSuite.HEARTS, CardSuite.DIAMONDS, CardSuite.CLUBS, CardSuite.SPADES ], count: int = 1 ) -> None:
        """
        Populate this with a new set of cards.

        :param suites: The suites available in the deck. Default to all suites.
        :param count: how many times to generate that suite(s) of cards
        """

        # Create a set of 13 cards corresponding to whatever suites where passed.
        # No params set should result in 4 suites and 52 cards.
        for suite in suites:
            # For every suite, get 14 cards ( 1 -> 13, not 0 -> 12 )
            # Ace on bottom. King on top. Extra for loop to solve a memory repetition bug.
            for _ in range( count ):
                card_stack: list[ Card ] = [ Card( num, suite ) for num in range( 1, 14 ) ]
                self._deck.extend( card_stack )

    def shuffle( self ) -> None:
        """
        Shuffles the deck in-place.
        """
        for index in range( self.size() - 1, 0, -1 ):
            rand_index = random.randint( 0, index )
            self._deck[ index ], self._deck[ rand_index ] = self._deck[ rand_index ],self._deck[ index ]

    def size( self ) -> int:
        """
        Return the amount of cards left in the deck
        """
        return len( self._deck )

    def add( self, new_card: Card ) -> None:
        """
        Add a card to the top of this deck.
        """
        self._deck.append( new_card )

    def take( self, amount: int = 1 ) -> list[ Card ] | None:
        """
        Take a card off the top of the deck. This removes that card from the deck.
        
        :param int amount: The amount of cards to take off the top
        """
        if self.size() == 0:
            return None
        return [ self._deck.pop() for _ in range( amount ) ]

    def peek( self ) -> Card | None:
        """
        Take a peek at the card on top. Does not remove it from the deck.
        """
        if self.size() == 0:
            return None
        return self[ -1 ]

    def to_iterable( self ) -> list[ Card ]:
        """
        Used for getting the actual card deck instead of accessing individual pieces.
        """
        return self._deck

    def get_card_at_index( self, index: int ) -> Card | None:
        try:
            return self._deck[ index ]
        except:
            return None

    def render( self, x_offset, y_offset, starting_offset: int = 0 ) -> list[ str ]:
        """
        Returns render instructions for every card in this deck.
        """
        render_instructions: list[ str ] = []

        # For every card in this, get whether it's visible or not. If so, we add three lines.
        # Otherwise, we skip 7 lines.
        for card_index in range( starting_offset,  self.size() ):
            card = self._deck[ card_index ]

            # If this is the last card on the deck, set it to be visible.
            if card_index == len( self._deck ) - 1:
                card.visible = True

            render_instructions.extend( card.render( x_offset, y_offset ) )

            # Increment the y_offset for the next card
            y_offset += 2

        return render_instructions

    def __eq__( self, value: object ) -> bool:
        if type( value ) is not Deck:
            return False

        # A deck of cards is equal to another if every card
        # in a given index is the same in each deck
        if value.size() != self.size():
            return False

        # Compare indexes
        for index in range( self.size() ):
            if self._deck[ index ] != value._deck[ index ]:
               return False 

        return True

    def __str__( self ) -> str:
        return f"Deck, size { self.size() }"

    def __getitem__( self, index: int ) -> Card:
        return self._deck[ index ]
