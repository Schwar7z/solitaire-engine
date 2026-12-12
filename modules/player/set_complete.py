
from modules.player.action import Action

class SetComplete( Action ):
    """
    A Set complete is when a player completes a set and 13 cards go buh bye
    """
    def __init__( self ):
        super().__init__()

    def __str__( self ) -> str:
        return "SetComplete()"