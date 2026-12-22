import pathlib
import sys

sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from load_balancer_index.core import Backend, LoadBalancer, NoHealthyBackend, make_index

lb=LoadBalancer([Backend("web-1"),Backend("web-2")]); lb.health_check({"web-2":False})
assert all(lb.round_robin().name=="web-1" for _ in range(6)); print("PASS unhealthy backend never receives traffic")
lb.health_check({"web-1":False})
try:
    lb.least_connections(); raise SystemExit("FAIL routed with all backends down")
except NoHealthyBackend: print("PASS all-backends-down fails loudly, no silent routing")
assert make_index(10,100).lookup("evt-9","S099")["row"]["seat"]=="S099"
print("PASS composite-key index returns the exact seat row")
print("EVAL GATE: PASS")
