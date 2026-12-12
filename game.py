import sys

from modules.games.spider import SpiderSolitaire
from modules.games.solitaire import KlondikeSolitaire

from modules.games.game_mode import GameMode
from modules.interface.board import Board
from modules.interface.renderer import Renderer

import subprocess
import keyboard
from pynput.mouse import Listener

# The engine for which game you want to play.
if __name__ == "__main__":
    def get_new_game() -> GameMode:
        if game_mode == "spider":
            return SpiderSolitaire()
        elif game_mode == "solitaire":
            return KlondikeSolitaire()
        else:
            raise Exception( f"Invalid game { game_mode }" )
            
    # If no arguments are provided, then print a list of games
    if len( sys.argv ) == 1:
        print( "Games available:" )
        print( "   spider - Spider Solitaire" )
        print( "   solitaire - Klondike Solitaire" )
        exit()

    # Otherwise, get the game they want to play!
    game_mode = sys.argv[ 1 ]

    # Initialize the game board
    game_board: Board = Board( get_new_game() )

    # When this is instantiated, it will draw an initial array of pixels.
    render_engine: Renderer = Renderer( game_board )

    # This stores the last pressed key
    last_key_input = ""

    # Clear the screen for next frame
    subprocess.run( "cls", shell = True) 

    def handle_scroll( x, y, dx, dy ):
        render_engine.do_scroll( dy )

    # Register a scroll listener
    scroll_listener = Listener(
        on_move = lambda x, y: None,
        on_click = lambda x, y, button, pressed: None,
        on_scroll = handle_scroll,
    )

    scroll_listener.start()

    render_engine.initial_render()
    render_engine.display()
    
    while render_engine.run:

        # Get the next key press
        event = keyboard.read_event( True )

        if event.event_type != "down":
            # Key event is up. Set last key to ""
            last_key_input = ""
            continue

        # Check if the key is different ( ignore repeats )
        if last_key_input == event.scan_code:
            continue
        
        # If the key is N, then reset the game
        if event.scan_code == 49:
            game_board = Board( get_new_game() )
            render_engine = Renderer( game_board )
            render_engine.initial_render()
            render_engine.display()

        # Otherwise we either have a new keypress or a different key.
        render_engine.handle( event.scan_code )

        # If we're not quitting, display the updated board.
        if render_engine.run:
            render_engine.display()

        last_key_input = event.scan_code
