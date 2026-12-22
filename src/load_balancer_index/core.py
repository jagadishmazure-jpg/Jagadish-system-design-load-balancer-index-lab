"""Load balancing strategies + index vs full-scan lookup."""
import bisect
import hashlib
from dataclasses import dataclass, field


class NoHealthyBackend(Exception): pass
@dataclass
class Backend:
    name: str; healthy: bool = True; active: int = 0
@dataclass
class LoadBalancer:
    backends: list; _rr: int = 0
    def healthy(self): return [b for b in self.backends if b.healthy]
    def _require(self):
        h=self.healthy()
        if not h: raise NoHealthyBackend("no healthy backend available")
        return h
    def round_robin(self):
        h=self._require(); b=h[self._rr%len(h)]; self._rr+=1; return b
    def least_connections(self):
        return min(self._require(),key=lambda b:b.active)
    def ip_hash(self,client_ip):
        h=self._require()
        return h[int(hashlib.sha256(client_ip.encode()).hexdigest(),16)%len(h)]
    def health_check(self,results):
        for b in self.backends:
            if b.name in results: b.healthy=bool(results[b.name])
        return [b.name for b in self.healthy()]
@dataclass
class SeatIndex:
    keys: list = field(default_factory=list)
    rows: dict = field(default_factory=dict)
    def insert(self,event_id,seat,row):
        key=(event_id,seat)
        if key in self.rows: raise ValueError(f"duplicate key {key}")
        bisect.insort(self.keys,key); self.rows[key]=row
    def lookup(self,event_id,seat):
        key=(event_id,seat); i=bisect.bisect_left(self.keys,key)
        comparisons=max(1,len(self.keys).bit_length())
        row=self.rows[key] if i<len(self.keys) and self.keys[i]==key else None
        return {"row":row,"comparisons":comparisons,"method":"index"}
    def scan_lookup(self,event_id,seat):
        for n,key in enumerate(self.keys,1):
            if key==(event_id,seat):
                return {"row":self.rows[key],"comparisons":n,"method":"scan"}
        return {"row":None,"comparisons":len(self.keys),"method":"scan"}
    def range_for_event(self,event_id):
        lo=bisect.bisect_left(self.keys,(event_id,""))
        hi=bisect.bisect_right(self.keys,(event_id,"\uffff"))
        return [self.rows[k] for k in self.keys[lo:hi]]
def make_index(n_events=10,seats_per_event=100):
    idx=SeatIndex()
    for e in range(n_events):
        for s in range(seats_per_event):
            idx.insert(f"evt-{e}",f"S{s:03d}",{"event":f"evt-{e}","seat":f"S{s:03d}","status":"available"})
    return idx
