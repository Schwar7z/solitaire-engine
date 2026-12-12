from modules.cards.card_deck import Deck

class GameMode():
    """
    A generic pattern for all game modes to follow.
    """

    _wells: int = 0
    _foundations: int = 0

    _initial_layout: list[ int ] = []

    _deck: Deck

    game_mode_id: int = 0

    def __init__( self, game_mode_id: int, wells: int, foundations: int, layout: list[ int ], deck: Deck ):
        self._wells = wells
        self._foundations = foundations

        # Layouts are defined as rows of columns of how many. We can always assume the last card is turned over.
        # There should never be more or less items in the layout array than foundations.
        self._initial_layout = layout

        self._deck = deck

        self.game_mode_id = game_mode_id

    def get_well_count( self ) -> int:
        return self._wells

    def get_foundation_count( self ) -> int:
        return self._foundations

    def get_starting_layout( self ) -> list[ int ]:
        return self._initial_layout

    def get_deck( self ) -> Deck:
        return self._deck

    def check_for_finished_set( self, foundation: Deck ) -> bool:
        return False

    def deal_cards( self, current_board ) -> None:
        pass

    def undo_deal( self, current_board ) -> None:
        pass

    def check_win( self, current_board ) -> bool:
        return False