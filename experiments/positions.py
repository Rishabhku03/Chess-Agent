"""Fixed legal starting positions for the playoff."""

from __future__ import annotations

import chess


PLAYOFF_POSITIONS: tuple[dict[str, str], ...] = (
    {"name": "standard", "fen": chess.STARTING_FEN},
    {
        "name": "italian",
        "fen": "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 1",
    },
    {
        "name": "ruy_lopez",
        "fen": "r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
    },
    {
        "name": "qgd",
        "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 0 4",
    },
    {
        "name": "kpk",
        "fen": "8/5pk1/6p1/8/3K4/5P2/6P1/8 w - - 0 1",
    },
    {
        "name": "krk",
        "fen": "8/8/4k3/8/8/4K3/8/R7 w - - 0 1",
    },
    {
        "name": "castling",
        "fen": "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
    },
    {
        "name": "en_passant",
        "fen": "8/8/8/3pP3/8/8/8/4K2k w - d6 0 1",
    },
    {
        "name": "promotion",
        "fen": "8/P7/8/8/8/8/8/4K2k w - - 0 1",
    },
)


assert all(
    chess.Board(position["fen"]).is_valid() for position in PLAYOFF_POSITIONS
)
