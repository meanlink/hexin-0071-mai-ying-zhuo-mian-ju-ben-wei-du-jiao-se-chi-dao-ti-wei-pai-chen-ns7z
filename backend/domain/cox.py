from hashlib import sha256
import json

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp


def vector(row):
    return np.asarray([row["ack_minutes"]/12,float(row["remote"]),row["rehearsals"]/8])


def fit(history):
    x=np.asarray([vector(row) for row in history])
    times=np.asarray([row["waited"] for row in history])
    events=np.asarray([row["arrived"] for row in history])
    unique=np.unique(times[events])
    if len(unique)<5 or np.count_nonzero(~events)<5:
        raise ValueError("Insufficient observed arrivals or censoring")
    timeline=[(t,(times==t)&events,times>=t) for t in unique]

    def partial(beta):
        eta=x@beta
        loss=0.5*sum(beta**2)
        grad=beta.copy()
        for _,happened,risk in timeline:
            weighted=logsumexp(eta[risk])
            count=np.count_nonzero(happened)
            loss+=count*weighted-eta[happened].sum()
            grad+=count*(np.exp(eta[risk]-weighted)@x[risk])-x[happened].sum(axis=0)
        return float(loss),grad

    model=minimize(partial,np.zeros(x.shape[1]),jac=True,method="L-BFGS-B")
    if not model.success:
        raise ValueError("Cox partial likelihood did not converge")
    baseline=[(int(t),float(np.count_nonzero(happened)/np.exp(x[risk]@model.x).sum()))
              for t,happened,risk in timeline]
    digest=sha256(json.dumps(history,sort_keys=True).encode()).hexdigest()
    return model.x,baseline,digest


def relative_hazard(beta,row):
    return float(np.exp(beta@vector(row)))


def arrival_probability(risk,baseline,start,end):
    exposure=sum(h for t,h in baseline if start<t<=end)
    return -float(np.expm1(-risk*exposure))
