from modules.interface.board import Board

import subprocess

class Renderer():

    window_width: int = 140
    window_height: int = 40

    sidebar_start: int = 140
    
    game_board: Board

    card_region_start_x: int = 6
    card_region_start_y: int = 14
    col_spacing: int = 12

    # The update buffer is a list of commands and should be flushed every frame. 
    update_buffer: list[ str ]

    run: bool = True

    # Which foundation is currently in focus.
    cursor_foundation_index: int = 0

    # 0 is bottom of the foundation ( or... top I guess ).
    cursor_card_index: int = 0

    # Used for scrolling
    max_rows: int = 10
    scroll_offset: int = 0
    
    def __init__( self, game_board: Board ) -> None:
        """
        This is the rendering engine for the game.
        """
        self.game_board = game_board
        self.update_buffer = []
        self.cursor_foundation_index = 0

        # Set this to the last card in the first foundation
        self.cursor_card_index = self.game_board.foundations[ self.cursor_foundation_index ].size() - 1

        # Set the bottom left card to selected.
        starting_card = self.game_board.get_card( 0, self.game_board.foundations[ 0 ].size() - 1 )
        if starting_card is not None:
            starting_card.cursor_on = True

    def initial_render( self ):

        # Render instructions
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.2.W - Up" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.3.A - Left" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.4.S - Down" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.5.D - Right" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.6.F - Deal Cards" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.7.Space - Select" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start + 20 }.2.R - Refresh Screen" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start + 20 }.3.N - New Game" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start + 20 }.5.CTRL - Undo" )
        self.update_buffer.append( f"TXT.{ self.sidebar_start + 20 }.10.ESC - Exit" )
        
        # Render all of the foundations
        for foundation_index in range( len( self.game_board.foundations ) ):
            current_foundation = self.game_board.foundations[ foundation_index ]

            # Space out every foundation by a certain amount dependent on the foundation index.
            deck_render_instructions = current_foundation.render( self.card_region_start_x + ( self.col_spacing * foundation_index ), self.card_region_start_y )
            self.update_buffer.extend( deck_render_instructions )
        
    def display( self ):
        """
        Go through the updates buffer and write them to the pixel buffer
        """
        all_prints: str = ""

        # Get the instructions for every deck
        for foundation_index in range( len( self.game_board.foundations ) ):
            current_foundation = self.game_board.foundations[ foundation_index ]

            # Space out every foundation by a certain amount dependent on the foundation index.
            # Only get so many rows at a time
            
            deck_render_instructions = current_foundation.render( self.card_region_start_x + ( self.col_spacing * foundation_index ), self.card_region_start_y, self.scroll_offset )
            self.update_buffer.extend( deck_render_instructions )

        for instruct in self.update_buffer:
            try:
                data: list[ str ] = instruct.split( "." )

                # Command is always the first part
                command = data[ 0 ]
                x = int( data[ 1 ] )
                y = int( data[ 2 ] ) 

                if command == "SET":
                    # Set a position to a character.
                    all_prints += self.format_char( x, y, data[ 3 ] )
                if command == "TXT":
                    # Write text. The coordinates are a bit funky.
                    all_prints += self.format_char( x, y, data[ 3 ] )
                if command == "BLK":
                    # Blank out a section
                    for row in range( int( data[ 3 ] ) ):
                        # Cards are always 11 chars across
                        all_prints += self.format_char( x, y + row, "           " )
            except:
                print( f"Failing command! {instruct}" )

        # Put the cursor at the bottom of the screen
        all_prints += self.format_char( 0, 0, "" )
        
        print( all_prints )

        self.update_buffer.clear()

    def do_scroll( self, scroll_amount: int ) -> None:
        # Avoid updates if we don't need to
        previous = self.scroll_offset
        self.scroll_offset -= scroll_amount
        self.update_buffer.append( f"TXT.{ self.sidebar_start}.21.Scrolled: { str( self.scroll_offset ).rjust( 3 ) } { str( scroll_amount ).rjust( 2 ) }" )

        # Never go too far down.
        if self.scroll_offset < 0:
            self.scroll_offset = 0

        # Add instructions to blank where the last cards were in every foundation.
        if previous < self.scroll_offset:

            # If we scroll up, we need to hide the below. Otherwise it'll just be drawn over if we scroll down.
            for foundation in self.game_board.foundations:
                bottom_card_visually = foundation.peek()
                if bottom_card_visually is None:
                    break

                # There's room for optimization of not blanking so many characters. We just need to be able to tell
                # when the last card is visible and then being hidden.
                self.update_buffer.append( f"BLK.{ bottom_card_visually.card_draw_x - 1 }.{ bottom_card_visually.card_draw_y - 1 }.{ 7 }" )

        if previous != self.scroll_offset:
            self.display()

    def handle( self, key: int ):
        """
        Handles the current keyboard input
        """

        previous_card = self.game_board.get_card( self.cursor_foundation_index, self.cursor_card_index )
        if previous_card is not None:
            previous_card.cursor_on = False
        self.update_buffer.append( f"TXT.{ self.sidebar_start }.20.Pressed: { str( key ).rjust( 2 ) }")

        if key == 1:
            # Esc
            print( "Buh-bye! Thanks for playing!" )
            self.run = False
        elif key == 16:
            self.game_board.clear_selected_card()
        elif key == 29:
            # Undo!
            # Get the last move for the blank instruction
            if len( self.game_board.actions_stack ) == 0:
                return

            last_move = self.game_board.actions_stack[ -1 ]

            # This is all made a bit complex by being able to undo a lot of things at once.
            ( move_type, amount_moved ) = self.game_board.undo_move()
            if move_type != "":
                # Reset the cursor position to whatever the first foundation is.
                # On a deal, this will be the first foundation, on a move, this will be whatever it was moved from.
                
                # And blank out the previous card positions
                if move_type == "move":
                    self.cursor_foundation_index = last_move.foundation_from
                    self.cursor_card_index = last_move.foundation_from_index
                    # self.update_buffer.append( f"SET.{ self.sidebar_start }.33.F:{ str( self.cursor_foundation_index ).rjust( 2 ) },I:{ str( self.cursor_card_index ).rjust( 2 ) }")
                    self.update_buffer.append( f"BLK.{ last_move.cards[ 0 ].card_draw_x - 1 }.{ last_move.cards[ 0 ].card_draw_y - 1}.{ amount_moved * 7 }" )
                elif move_type == "deal":

                    # If we're on the last row, then move the cursor down
                    if self.cursor_card_index >= self.game_board.foundations[ self.cursor_foundation_index ].size():
                        self.cursor_card_index = self.cursor_card_index - 1

                    for foundation in self.game_board.foundations:
                        top_card = foundation.peek()
                        if top_card is None:
                            break

                        self.update_buffer.append( f"BLK.{ top_card.card_draw_x -1 }.{ top_card.card_draw_y + 6 }.{ 3 }" )
                elif move_type == "set_complete":
                    pass
            
        elif key == 31:
            # W
            # Move visually up the foundation
            # Get the current foundation and make sure we aren't going past the size
            if self.cursor_card_index < self.game_board.foundations[ self.cursor_foundation_index ].size() - 1:
                self.cursor_card_index += 1
        elif key == 30:
            # A
            # Move the cursor to the foundation left of current
            if self.cursor_foundation_index > 0:
                self.cursor_foundation_index -= 1

                # This is possible, but we need to make sure we're not going to be in an invalid spot
                # on the next foundation.
                # if self.game_board.foundations[ self.cursor_foundation_index ].size() <= self.cursor_card_index:
            else:
                # Wrap
                self.cursor_foundation_index = len( self.game_board.foundations ) - 1

            # Quality of life, always snap to the top of a foundation when going left or right
            self.cursor_card_index = self.game_board.foundations[ self.cursor_foundation_index ].size() - 1
        elif key == 17:
            # S
            # Move visually down the foundation
            if self.cursor_card_index > 0:
                self.cursor_card_index -= 1
        elif key == 32:
            # D
            # Move cursor to the foundation on the right. Make sure we aren't exceeding the foundation count.
            if self.cursor_foundation_index < len( self.game_board.foundations ) - 1:
                self.cursor_foundation_index += 1

                # This is possible, but we need to make sure we're not going to be in an invalid spot
                # on the next foundation.
                
            else:
                # If we're at the end, then wrap
                self.cursor_foundation_index = 0
            #if self.game_board.foundations[ self.cursor_foundation_index ].size() <= self.cursor_card_index:
            self.cursor_card_index = self.game_board.foundations[ self.cursor_foundation_index ].size() - 1
        elif key == 33:
            # Deal cards!
            # I... don't know how to go about this at the moment since games do different dealing methods. I might make it
            # so the game_mode handles it, or at least this refers to the game board and tells it to do whatever.
            self.game_board.deal_cards()

            if self.game_board.reserve_deck.size() == 0:
                # Blank the reserver deck
                pass

        elif key == 57:
            # Space
            # Select the current card at the current x y
            # Get the card first before we handle the action in case we need to BLANK
            ( amount_moved, card ) = self.game_board.handle_card_action( self.cursor_foundation_index, self.cursor_card_index )

            if amount_moved > 0 and card is not None:
                # The card has it's original x and y offset
                # The amount moved tells us how many rows to blank using the formula 7 + ( 3 * amount - 1 )
                # Blank out the bottom part of this column using BLK instructions
                
                # I'm making a special case for 13 cars, which usually means a set.
                if amount_moved == 13:
                    # Blank the entire row 
                     self.update_buffer.append( f"BLK.{ ( self.cursor_foundation_index * 11 ) + self.card_region_start_x }.{ 0 }.{ 3 * 20 }" )
                     self.cursor_card_index = self.game_board.foundations[ self.cursor_foundation_index ].size() - 1

                self.update_buffer.append( f"BLK.{ card.card_draw_x - 1 }.{ card.card_draw_y - 1 }.{ 7 + ( 3 * amount_moved - 1 ) }" )
        elif key == 19:
            # R
            # Refresh the entire screen
            subprocess.run( "cls", shell = True) 
            self.initial_render()

        # Set the current card as marked
        current_card = self.game_board.get_card( self.cursor_foundation_index, self.cursor_card_index )
        if current_card is not None:
            current_card.cursor_on = True
        else:
            # Render an empty card.
            pass
        
    def format_char( self, x: int, y: int, char ) -> str:
        return f"\033[{ str( y ) };{ str( x ) }H{ char }"