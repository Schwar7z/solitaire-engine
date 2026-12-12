# A card in a deck of cards.
from modules.cards.card_suites import CardSuite
from colorama import Fore
class Card():
    """
    A single card in a deck of cards.
    """

    # These are the properties of the card
    # 1 to 13, 1 being aces, 11, 12, 13 being joker, queen, king respectively.
    number: int = 0

    # A, 2-10, J, Q, K
    card_face: str = str( number )

    # The ascii version of the card is available via the value of the enum
    suite: CardSuite = CardSuite.HEARTS

    # If this isn't visible, the back is showing, otherwise, we can see the number.
    visible: bool = False

    # Whether or not the cursor is on this card
    cursor_on: bool = False
    selected: bool = False

    card_draw_x: int
    card_draw_y: int

    def __init__( self, number: int, suite: CardSuite ):
        self.number = number
        self.suite = suite

        if self.number == 11:
            self.card_face = "J"
        elif self.number == 12:
            self.card_face = "Q"
        elif self.number == 13:
            self.card_face = "K"
        elif self.number == 1:
            self.card_face = "A"
        else:
            self.card_face = str( self.number )

        self.card_draw_x = 0
        self.card_draw_y = 0

        self.visible = False
        
        self._blank_card_construction: str = " --------- | /#####\\ |"
        self._full_card_construction: str = f" --------- | { self.card_face.ljust( 2, " " ) } { self.suite.value }    ||         ||    { self.suite.value }    ||         ||    { self.suite.value } { self.card_face.rjust( 2, " " ) } | --------- "

    # Render the card into ascii
    def render( self, x_offset: int, y_offset: int ) -> list[ str ]:
        """
        Get a list of render commands on how to draw this card.

        :param int x_offset: The x offset to start the render instructions
        :param int y_offset: the y offset to start the render instructions at
        :param bool set: Whether or not this is a SET render or MOVE render
        """
        # We need to supply render instructions for this card.
        # Very basically, they are going to be "SET X,Y,CHAR for every pixel."

        # A card is an 11 x 7 item, or an 11 x 3 for hidden.

        # This gets swapped with whatever applicable card state we have.
        construct_to_use: str = self._blank_card_construction
        if self.visible:
            construct_to_use = self._full_card_construction

        if self.cursor_on:
            construct_to_use = construct_to_use.replace( "|", "\u2551" ).replace( "-", "\u2550" )

        if self.selected:
            construct_to_use = construct_to_use.replace( " ", "#" )

        # Set these to use when clearing the card
        self.card_draw_x = x_offset
        self.card_draw_y = y_offset

        instruction_list = []
        for row in range( len( construct_to_use ) // 11 ):
            for col in range( 11 ):
                # Pick the char out of the contructed thing
                positions = f"{ col + x_offset - 1 }.{ row + y_offset - 1 }.{ construct_to_use[ ( row * 11 ) + col ] }"

                instruction_list.append( f"SET.{ positions }" )

        return instruction_list
    
    def __str__( self ) -> str:
        return f"Card { self.suite } { self.number }"

    def __eq__( self, value: object | Card ) -> bool:
        if type( value ) != Card:
            return False

        # If we have the same number and suite, we're good!
        return ( value.suite == self.suite and value.number == self.number )