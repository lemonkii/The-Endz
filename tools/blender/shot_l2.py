"""Only the skyline landmarks of shot_l.py (Tower Bridge, the Shard, the Gherkin, the Cheesegrater, the Eye), not the street furniture. bash lm2.sh"""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
_s = open(H_ + '/shot_l.py', encoding='utf8').read(); exec(_s[_s.index('import sys, os'):_s.index('# ------')]); exec(_s[_s.index('FL = {}'):])
