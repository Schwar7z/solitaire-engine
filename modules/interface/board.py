from modules.games.game_mode import GameMode
from modules.cards.card_deck import Deck
from modules.cards.card import Card

from modules.player.action import Action
from modules.player.move import Move
from modules.player.deal import Deal
from modules.player.set_complete import SetComplete

class Board():
    """
    A game board is the logical layout of a game. For spider, it would be the deck, 8 wells, and 8 foundations.
    """
    wells: list[ Deck ] = []
    foundations: list[ Deck ] = []

    reserve_deck: Deck

    selected_card: Card | None
    selected_card_foundation: int
    selected_card_index: int

    current_game_mode: GameMode | None

    actions_stack: list[ Action ]

    def __init__( self, game_mode: GameMode | None ):
        """
        Creates a new board for the game. Controls where cards are and how they're setup.
        """

        # Instantiate the number of wells and foundations. I'm using the deck class since a stack of cards
        # is basically a deck of cards. We just don't generate any and add it to as is.
        self.foundations = []
        self.wells = []

        self.reserve_deck = Deck()

        # The game board is now ready to be used by the rendering engine.
        self.actions_stack = []
        
        self.selected_card = None
        self.selected_card_foundation = 0
        self.selected_card_index = 0

        self.current_game_mode = game_mode

        if game_mode is None:
            # Usually, this is when we're restoring a save state.
            return
        
        self.wells = [ Deck() for _ in range( game_mode.get_well_count() ) ]
        for _ in range( game_mode.get_foundation_count() ):
            self.foundations.append( Deck() )

        self.reserve_deck = game_mode.get_deck()

        # Shuffle 'em
        self.reserve_deck.shuffle()

        # Get the starting layout for the cards
        starting_layout: list[ int ] = game_mode.get_starting_layout()

        # And then sort the deck into the foundations
        for foundation_index in range( game_mode.get_foundation_count() ):
            amount_to_take: int = starting_layout[ foundation_index ]

            cards_taken: list[ Card ] | None = self.reserve_deck.take( amount_to_take )
            if cards_taken is None:
                break

            for card in cards_taken:
                self.foundations[ foundation_index ].add( card ) 

    def set_selected_card( self, foundation_index, card_index ) -> bool:
        """
        Unsets the previous card and sets the current card as selected.
        """
        self.clear_selected_card()

        card_at_selection = self.get_card( foundation_index, card_index )
        if card_at_selection is None:
            return False

        if not card_at_selection.visible:
            return False

        self.selected_card = card_at_selection
        self.selected_card.selected = True

        self.selected_card_foundation = foundation_index
        self.selected_card_index = card_index

        return True

    def clear_selected_card( self ) -> None:
        """
        Utility to clear the selected card.
        """
        if self.selected_card is None:
            return
        
        self.selected_card.selected = False
        
        # Set the selected card to None
        self.selected_card = None

    def handle_card_action( self, foundation_index: int, card_index: int ) -> tuple[ int, ( Card | None ) ]:
        """
        If there is no selected card, then select it. Otherwise move the card stack to the 
        currently hightlighted card.

        :param int foundation_index: The card that was just selected's foundation index
        :param int card_index: Where in the foundation is that card
        :returns tuple: The action that was taken, the card it was performed on, and how many cards were moved.
        """
        if self.selected_card is not None:
            # move the card stack
            amount_moved = self.move_card_to_stack( self.selected_card_foundation, self.selected_card_index, foundation_index )
            card_moved = self.selected_card

            self.clear_selected_card()
            
            if amount_moved == 0:
                return( 0, None )
            
            return ( amount_moved, card_moved )

        if self.set_selected_card( foundation_index, card_index ):
            return ( 0, self.selected_card )

        return ( 0, None )

    def get_card( self, foundation_index: int, card_index: int ) -> Card | None:
        """
        Returns a card value at a certain foundation

        :param int foundation_index: The index of the foundation to retrieve
        :param int card_index: the index of the card in the specified foundation
        :return Card: The card at the specified location
        :raises: If attempting to get a card that's not available or in a foundation that doesn't exist.
        """
        if foundation_index > len( self.foundations ) or foundation_index < 0:
            raise Exception( f"Foundation index { foundation_index } out of bounds!" )
        elif self.foundations[ foundation_index ].size() <= card_index:
            return None
        
        try:
            return self.foundations[ foundation_index ].get_card_at_index( card_index )
        except:
            # There is no card at that position
            return None

    def deal_cards( self ) -> None:
        # Depending on the game mode, do whatever
        if self.reserve_deck.size() != 0:
            # Add a move
            self.actions_stack.append( Deal() )
            if self.current_game_mode is None:
                raise Exception( "Game is none! Can't deal cards in none game left beef!" )
            self.current_game_mode.deal_cards( self )

    def move_card_to_stack( self, source_foundation_index: int, source_card_index: int, destination_foundation_index: int, skip_adding_move: bool = False ) -> int:
        """
        Move either a single card, or a pile of cards to another stack.

        :param int source_foundation_index: The foundation to move the cards from.
        :param int source_card_index: The specific card to move over. If this card is below other cards, the pile above is moved.
        :param int destination_foundation_index: The foundation to move the card(s) to.
        :param bool skip_adding_move: Used when we're undoing a move so we don't end in a loop of moving a single card around.
        :returns int: The amount moved
        """

        if source_foundation_index > len( self.foundations ) or source_foundation_index < 0:
            raise Exception( f"Foundation index { source_foundation_index } out of bounds!" )
        elif self.foundations[ source_foundation_index ].size() <= source_card_index:
            raise Exception( f"Card index { source_card_index } in foundation { source_foundation_index } is out of bounds!")
        elif destination_foundation_index > len( self.foundations ) or source_foundation_index < 0:
            raise Exception( f"Destination foundation is out of bounds!" )

        if source_foundation_index == destination_foundation_index and source_card_index == self.selected_card_index:
            # Don't do anything. We're moving to the same position so the user is probably trying to cancel.
            return 0

        #TODO implement the rules engine here.

        # The amount of cards to take is ( size of the stack - 1 ) - source_card_index.
        cards_to_move: list[ Card ] | None = self.foundations[ source_foundation_index ].take( ( self.foundations[ source_foundation_index ].size() ) - source_card_index )
        if cards_to_move is None:
            return 0
        
        # Since the top card is the first card, we should reverse the array to maintain the direction of cards
        cards_to_move.reverse()

        # Used to get where the card will be placed for undoing moves.
        # Wouldn't it always be on the top of the founation no matter what?
        previous_foundation_size_before_add = self.foundations[ destination_foundation_index ].size()

        # And now add it to the destination foundation
        [ self.foundations[ destination_foundation_index ].add( card ) for card in cards_to_move ]
        if not skip_adding_move:
            new_move: Move = Move( cards_to_move, source_foundation_index, source_card_index, destination_foundation_index, previous_foundation_size_before_add )
            self.actions_stack.append( new_move )

        # Check to see if we just made a big thing.
        if self.current_game_mode is None:
            raise Exception( "Game is none! Can't check for finished cards in null game!" )
        did_finish_set = self.current_game_mode.check_for_finished_set( self.foundations[ destination_foundation_index ] )

        if did_finish_set:
            print( "SUCCESS! WELL DONE!".ljust( 20 ) )

            # Move the finished set to a foundation
            set = self.foundations[ destination_foundation_index ].take( 13 )
            if set is None:
                # Huh?
                return 0

            # Find the next empty well
            for well in self.wells:
                if well.size() != 0:
                    continue

                # Nice!
                well._deck.extend( set )
                return 13
            

        return len( cards_to_move )

    def undo_move( self ) -> tuple[ str, int ]:
        """
        Undo a move.

        :returns: The type of move that was undone and the amount of cards affected.
        """
        if len( self.actions_stack ) == 0:
            return ( "", -1 )

        last_move = self.actions_stack.pop()

        if type( last_move ) is Move:
            # We want to set the card that was revealed to be hidden
            # This is possible by getting the source foundation and just setting the top card to hidden
            # before we do any moving.
            # This is causing a bug.
            card_on_top: Card | None = self.foundations[ last_move.foundation_from ].peek()
            if card_on_top is not None:
                card_on_top.visible = False

            amount_moved = self.move_card_to_stack( last_move.foundation_to, last_move.foundation_to_index, last_move.foundation_from, True )

            return ( "move", amount_moved )
        elif type( last_move ) is Deal:
            # Leave it to the game mode to figure out how to undo a deal.
            if self.current_game_mode is None:
                raise Exception( "Game is none! Can't undo a move in none game!" )
            
            self.current_game_mode.undo_deal( self )

            return ( "deal", 0 )
        elif type( last_move ) is SetComplete:
            
            return( "set_complete", 0 )
        return ( "", -1 )

    def __eq__(self, value: object | Board ) -> bool:
        if type( value ) is not Board:
            return False

        # If the two game modes are different, then these boards prooobably aren't the same
        if self.current_game_mode is None:
            if value.current_game_mode is not None:
                return False
            
        if self.current_game_mode is not None:
            if value.current_game_mode is None:
                return False
            
            if self.current_game_mode.game_mode_id != value.current_game_mode.game_mode_id:
                return False

        # If two boards are equal, they have the same foundation and well counts and the same cards in the same positions.
        # This is used to verify save files, mostly.
        if self.reserve_deck.size() != value.reserve_deck.size():
            return False

        if self.reserve_deck != value.reserve_deck:
            return False

        if len( self.foundations ) != len( value.foundations ):
            return False

        # Compare foundation decks
        for foundation_index in range( len( self.foundations ) ):
            if self.foundations[ foundation_index ] != value.foundations[ foundation_index ]:
                return False

        for well_index in range( len( self.wells ) ):
            if self.wells[ well_index ] != value.wells[ well_index ]:
                return False

        return True