
from modules.player.action import Action

class Deal( Action ):
    """
    A Deal is when the player takes cards from the reserve deck.
    """
    def __init__( self ):
        super().__init__()

    def __str__( self ) -> str:
        return "Deal()"