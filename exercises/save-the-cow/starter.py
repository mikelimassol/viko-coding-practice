from enum import Enum

class GameStatus(Enum):
    WIN = "win"
    LOSE = "lose"
    ONGOING = "ongoing"


class GameOverError(RuntimeError):
    pass


class SaveTheCow:
    def __init__(self, word):
        self.remaining_guesses = 9

    def guess(self, char):
        pass

    def get_masked_word(self):
        pass

    def get_status(self):
        pass
