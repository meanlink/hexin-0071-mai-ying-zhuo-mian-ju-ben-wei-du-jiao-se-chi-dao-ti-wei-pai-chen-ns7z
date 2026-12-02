from math import ceil, exp
from random import Random


def arrivals():
    rng=Random(202671)
    for index in range(162):
        ack=rng.randint(0,28)
        remote=bool(index%3==0)
        rehearsals=rng.randrange(0,17)
        risk=exp(-1.55*ack/12-0.62*remote+0.66*rehearsals/8)
        event=max(1,ceil(rng.expovariate(0.15*risk)))
        censor=rng.randint(9,34)
        yield f"ARR-{index:03}",ack,remote,rehearsals,min(event,censor),event<=censor
