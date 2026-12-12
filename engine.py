"""Deterministic European option scenarios; zero rates, no execution."""
import math

def premium(kind,s,k,days,vol):
    if kind not in ('call','put') or not all(math.isfinite(x) for x in (s,k,days,vol)) or min(s,k)<=0 or min(days,vol)<0: raise ValueError('Invalid inputs')
    intrinsic=max(0,s-k) if kind=='call' else max(0,k-s)
    if days==0 or vol==0:return intrinsic
    z=vol*math.sqrt(days/365); d1=math.log(s/k)/z+z/2; d2=d1-z
    cdf=lambda x: math.erfc(-x/math.sqrt(2))/2
    return max(0,s*cdf(d1)-k*cdf(d2) if kind=='call' else k*cdf(-d2)-s*cdf(-d1))

def volatility(closes):
    import statistics
    if len(closes)<31 or any(not math.isfinite(x) or x<=0 for x in closes):raise ValueError('Need 31 valid consecutive daily closes')
    return statistics.stdev(math.log(b/a) for a,b in zip(closes[-31:-1],closes[-30:]))*math.sqrt(365)

def legs(strategy,s):
    return {'call':[('call',s)],'put':[('put',s)],'straddle':[('call',s),('put',s)],'strangle':[('call',s*1.05),('put',s*.95)]}[strategy]

def cost(strategy,s,days,vol):return sum(premium(k,s,x,days,vol) for k,x in legs(strategy,s))
def settlement(strategy,s,end):return sum(max(0,end-x) if k=='call' else max(0,x-end) for k,x in legs(strategy,s))
