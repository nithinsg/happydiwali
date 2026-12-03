"""Earlier hub-and-spoke model: 2 lakh AI-read chest X-rays at camps, everyone 40+, no questionnaire tiers, no LDCT, no PACS engine."""
import numpy as np; rng=np.random.default_rng(5); N=20000; T=lambda a,b,c: rng.triangular(a,b,c,N)
X=200000; q=lambda x: np.percentile(x,[10,50,90])
ct=T(.40,.55,.75); dx=T(.40,.55,.70)                         # no navigator (general self-pay funnel)
c_asym=X*T(.24,.36,.52)/1000*T(.56,.72,.90)*ct*dx
c_sym=X*T(.04,.06,.09)*T(.005,.01,.02)*T(.7,.8,.9)*ct*dx      # symptomatic walk-ins caught on X-ray
c=c_asym+c_sym; early=c_asym*T(.25,.35,.50)+c_sym*T(.10,.20,.30)
for k,v in {"cancers":c,"stage I-II":early,"nodule/mass flags":X*T(.01,.02,.035),"CTs done after flag":X*T(.01,.02,.035)*ct,
            "other-disease findings":X*T(.08,.11,.15),"other-disease OP visits":X*T(.08,.11,.15)*T(.30,.45,.60)}.items():
    a,b,cc=q(v); print(f"{k:<26}{b:>9,.0f}  ({a:,.0f}-{cc:,.0f})")
