"""Slow but obviously correct. It must time out on the large cases."""


class RaffleDraw:
    def __init__(self, players):
        self._players = players

    def winner(self, number):
        if number >= 1:
            for name, tickets in self._players:
                if number <= tickets:
                    return name
                number -= tickets
        raise ValueError("no such ticket")
