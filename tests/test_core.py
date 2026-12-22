import pytest
from load_balancer_index.core import (
    Backend,
    LoadBalancer,
    NoHealthyBackend,
    SeatIndex,
    make_index,
)


def lb3(): return LoadBalancer([Backend("web-1"),Backend("web-2"),Backend("web-3")])
def test_round_robin_cycles():
    lb=lb3(); assert [lb.round_robin().name for _ in range(4)]==["web-1","web-2","web-3","web-1"]
def test_least_connections():
    lb=lb3(); lb.backends[0].active=9; lb.backends[1].active=1; lb.backends[2].active=4
    assert lb.least_connections().name=="web-2"
def test_ip_hash_sticky():
    lb=lb3(); assert lb.ip_hash("203.0.113.7").name==lb.ip_hash("203.0.113.7").name
def test_unhealthy_never_selected():
    lb=lb3(); lb.health_check({"web-2":False})
    assert "web-2" not in {lb.round_robin().name for _ in range(10)}
def test_all_down_raises():
    lb=lb3(); lb.health_check({"web-1":False,"web-2":False,"web-3":False})
    with pytest.raises(NoHealthyBackend): lb.round_robin()
def test_health_recovery():
    lb=lb3(); lb.health_check({"web-1":False}); lb.health_check({"web-1":True})
    assert "web-1" in [b.name for b in lb.healthy()]
def test_index_lookup_found():
    assert make_index(2,10).lookup("evt-1","S009")["row"]["seat"]=="S009"
def test_index_lookup_missing():
    assert make_index(2,10).lookup("evt-1","ZZZ")["row"] is None
def test_index_beats_scan():
    idx=make_index(10,100)
    assert idx.lookup("evt-9","S099")["comparisons"] < idx.scan_lookup("evt-9","S099")["comparisons"]
def test_scan_worst_case():
    assert make_index(10,100).scan_lookup("evt-9","S099")["comparisons"]==1000
def test_composite_range():
    assert len(make_index(3,25).range_for_event("evt-2"))==25
def test_duplicate_key_rejected():
    idx=SeatIndex(); idx.insert("evt-1","B12",{})
    with pytest.raises(ValueError): idx.insert("evt-1","B12",{})
