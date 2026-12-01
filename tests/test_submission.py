from pathlib import Path
import importlib.util
import json
import sys
import time
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import chess
from chess_tournament_api import Observation
from chess_student_app.validation import static_checks
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('candidate_module',ROOT/'submission/agent001.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def obs(board,history=(),clock=30):
    return Observation(board.fen(),tuple(history),clock,30.,.3,'white' if board.turn else 'black','anonymous',1,73190248)
def engine():
    a=m.GeneratedAgent()
    a.initialize(color='white',opponent_id='anonymous',time_control=(30.,.3),seed=73190248)
    return a._engine

class CandidateTests(unittest.TestCase):
    def test_static(self):
        self.assertTrue(all(x['passed'] for x in static_checks(ROOT/'submission/agent001.py')))
    def test_mate_blunders(self):
        data=json.loads((BASE/'fixtures/loss-positions.json').read_text())
        for row in data['fresh_position_reproductions']:
            if not row['opponent_mates_in_one_after_recorded_move']:
                continue
            b=chess.Board(row['fen'])
            move=engine().choose_move(obs(b,clock=row['recorded_clock_before']))
            b.push_uci(move)
            for reply in list(b.legal_moves):
                b.push(reply)
                mate=b.is_checkmate()
                b.pop()
                self.assertFalse(mate,(row['opponent'],move,reply.uci()))
    def test_evaluated_fallback_when_search_interrupted(self):
        e=engine()
        def interrupted(*args,**kwargs):
            raise m.SearchTimeout()
        e._root_search=interrupted
        b=chess.Board('6k1/8/8/8/8/8/q7/R5K1 w - - 0 1')
        move=e.choose_move(obs(b))
        self.assertEqual(move,'a1a2')
        self.assertTrue(e.last_result()['baseline_complete'])
    def test_nonstandard_history_preserved(self):
        e=engine()
        b=chess.Board('7k/8/8/8/8/8/8/R5K1 w - - 0 1')
        e._sync_board(obs(b))
        history=['a1a2','h8h7','a2a1','h7h8']*2
        for u in history:b.push_uci(u)
        rebuilt=e._sync_board(obs(b,history))
        self.assertTrue(rebuilt.is_repetition(3))
    def test_cache_halfmove_and_history(self):
        e=engine()
        b=chess.Board('7k/8/8/8/8/6K1/8/R7 w - - 0 70')
        e._set_repetitions(b)
        first=e._cache_key(b)
        b.halfmove_clock=97
        self.assertNotEqual(first,e._cache_key(b))
        b=chess.Board()
        e._set_repetitions(b)
        first=e._cache_key(b)
        for u in ['g1f3','g8f6','f3g1','f6g8']:b.push_uci(u)
        e._set_repetitions(b)
        current=e._cache_key(b)
        clean=chess.Board(b.fen())
        e._set_repetitions(clean)
        self.assertNotEqual(current,e._cache_key(clean))
    def test_push_pop_restores_context(self):
        e=engine();b=chess.Board();e._set_repetitions(b)
        key=e._cache_key(b);counts=dict(e._repetitions)
        for u in ['e2e4','g1f3']:
            token=e._push(b,chess.Move.from_uci(u));e._pop(b,token)
            self.assertEqual(key,e._cache_key(b));self.assertEqual(counts,e._repetitions)
    def test_mate_distance_conversion(self):
        e=engine()
        self.assertEqual(e._load_score(e._store_score(99998,1),5),99994)
        self.assertEqual(e._load_score(e._store_score(-99998,1),5),-99994)
    def test_edge_moves_and_clock(self):
        for fen in ['r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1',
                    '8/8/8/3pP3/8/8/8/4K2k w - d6 0 1',
                    '7k/P7/6K1/8/8/8/8/8 w - - 0 1',chess.STARTING_FEN]:
            b=chess.Board(fen);start=time.monotonic()
            move=engine().choose_move(obs(b,clock=.05))
            self.assertIn(chess.Move.from_uci(move),b.legal_moves)
            self.assertLess(time.monotonic()-start,.05)
    def test_fifty_move_cache_regression(self):
        e=engine()
        values=[]
        for clock in [0,97]:
            b=chess.Board(f'7k/8/8/8/8/6K1/8/R7 w - - {clock} 70')
            e._set_repetitions(b);e._deadline=time.monotonic()+10
            values.append(e._negamax(b,2,-m.MATE_SCORE,m.MATE_SCORE,1,0))
        self.assertGreater(values[0],0);self.assertEqual(values[1],0)

if __name__=='__main__':unittest.main(verbosity=2)
