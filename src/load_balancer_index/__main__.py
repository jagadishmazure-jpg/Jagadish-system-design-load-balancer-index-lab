from .core import Backend, LoadBalancer, make_index


def main():
    lb=LoadBalancer([Backend("web-1"),Backend("web-2"),Backend("web-3")])
    print("round robin:",[lb.round_robin().name for _ in range(6)])
    lb.backends[0].active,lb.backends[1].active,lb.backends[2].active=9,2,5
    print("least connections:",lb.least_connections().name)
    print("ip hash sticky:",lb.ip_hash("203.0.113.7").name,lb.ip_hash("203.0.113.7").name)
    print("healthy after check:",lb.health_check({"web-2":False}))
    print("round robin without web-2:",[lb.round_robin().name for _ in range(4)])
    idx=make_index()
    print("index lookup evt-9/S099:",idx.lookup("evt-9","S099"))
    print("scan lookup evt-9/S099 comparisons:",idx.scan_lookup("evt-9","S099")["comparisons"])
    print("seats for evt-1 via composite range:",len(idx.range_for_event("evt-1")))
if __name__=="__main__": main()
