"""BreatheEZ 2-lakh simulation (Monte Carlo, 20,000 runs). Triangular (low, base, high).
D = from published data, A = assumption. Output: median (10th-90th percentile)."""
import numpy as np, json
rng=np.random.default_rng(11); N=20000
T=lambda a,b,c: rng.triangular(a,b,c,N)
out={}
def rec(k,x): out[k]=x

# ---------- ALLOCATION (A) : 2,00,000 people over ~24 months ----------
CAMP=110000          # Engine A: ~15 camps/month x ~300 people, 2 portable X-ray units, Hyderabad catchment, age 40+
B_CT=20000           # Engine B: AI on existing chest CTs, 5 small tertiary hospitals (~8/day each)
B_CXR=55000          # Engine B: AI on existing chest X-rays (~45/day each)
B_LDCT=15000         # Engine B: Tier 1/2 LDCT done at partner sites (~6/day each)

# ---------- shared ----------
nav_dx   = T(.60,.72,.85)   # D/A: completion of work-up with navigator (Spalluto 59%, UK trials 80-94%)
y1=T(.005,.010,.020); y2=T(.002,.005,.012)        # D: NLST/NELSON/UKLS/Mumbai ; Tier 2 modelled (>=3 points)
s1=T(.60,.72,.86);    s2=T(.60,.80,.95)           # D: stage I-II share
cat3=T(.05,.08,.12)                               # D/A: Lung-RADS 3 (6-month LDCT)
cat4_1=T(.05,.09,.14); cat4_2=T(.05,.10,.16)      # D: Mumbai 13%, China 5.6%
cat2=T(.35,.45,.55)                               # A: low-risk nodules (annual LDCT)
pet_share=T(.6,.75,.9); biopsy_share=T(.3,.4,.5)  # A: of Lung-RADS 4

# ---------- ENGINE A ----------
symp=T(.04,.06,.09); t1=T(.04,.06,.09); t2=T(.03,.05,.08)
ldct_att=T(.60,.72,.85)
nA_symp=CAMP*symp; nA_t1=CAMP*(1-symp)*t1*ldct_att; nA_t2=CAMP*(1-symp)*t2*ldct_att
cxr_n=CAMP                                         # everyone gets the camp X-ray
# ---------- ENGINE B LDCT ----------
b_t1share=T(.45,.55,.65)
nB_t1=B_LDCT*b_t1share; nB_t2=B_LDCT*(1-b_t1share)
L1=nA_t1+nB_t1; L2=nA_t2+nB_t2; L=L1+L2
rec("LDCTs done (camp-referred)",nA_t1+nA_t2); rec("LDCTs done (partner sites)",B_LDCT+0*L); rec("LDCTs total",L)
# LDCT nodules
rec("LDCT: high-risk nodules (Lung-RADS 4)",L1*cat4_1+L2*cat4_2)
rec("LDCT: 6-month follow-up nodules (Lung-RADS 3)",L*cat3)
rec("LDCT: low-risk nodules, annual scan (Lung-RADS 2)",L*cat2)
c_ldct1=L1*y1*nav_dx; c_ldct2=L2*y2*nav_dx
rec("LDCT cancers: Tier 1",c_ldct1); rec("LDCT cancers: Tier 2",c_ldct2)
early_ldct=c_ldct1*s1+c_ldct2*s2
rec("PET-CTs from LDCT",(L1*cat4_1+L2*cat4_2)*pet_share)
rec("Biopsies / EBUS from LDCT",(L1*cat4_1+L2*cat4_2)*biopsy_share)
# camp X-ray
nod_flag=T(.01,.02,.035); ct_att=T(.55,.70,.85)
prev_cxr=T(.24,.36,.52)/1000; sens=T(.56,.72,.90); s_cxr=T(.25,.35,.50)
c_cxr=CAMP*prev_cxr*sens*ct_att*nav_dx
rec("Camp X-ray: nodule/mass flags -> CT",CAMP*nod_flag*ct_att)
rec("Camp X-ray cancers",c_cxr)
# symptomatic fast-track
c_symp=nA_symp*T(.005,.01,.02)*nav_dx; s_symp=T(.10,.20,.30)
rec("Fast-track (symptomatic) people",nA_symp); rec("Fast-track cancers",c_symp)

# ---------- ENGINE B incidental ----------
act=T(.08,.11,.15); hr_share=T(.25,.35,.45); m_hr=T(.06,.10,.15); m_fu=T(.005,.01,.02)
fu1=T(.60,.72,.85); fu0=T(.42,.48,.58); retain=T(.50,.65,.80); s_inc=T(.50,.60,.70)
nod=B_CT*act; hr=nod*hr_share; fu=nod-hr
rec("Partner CT: actionable nodules",nod); rec("Partner CT: high-risk nodules",hr); rec("Partner CT: follow-up nodules",fu)
rec("Partner CT: surveillance CTs generated (~2.5 each, follow-up group)",fu*fu1*2.5)
c_inc=(hr*m_hr+fu*m_fu)*fu1; c_inc_extra=(hr*m_hr+fu*m_fu)*(fu1-fu0)
rec("Partner CT cancers (all tracked)",c_inc); rec("  ...of which extra vs no tracking",c_inc_extra)
hrn=T(.007,.010,.02); ppv=T(.02,.05,.12); s_bx=T(.30,.40,.55)
c_bx=B_CXR*hrn*ppv*fu1
rec("Partner X-ray: high-risk nodule flags",B_CXR*hrn); rec("Partner X-ray cancers",c_bx)

# ---------- TOTALS ----------
tot=c_ldct1+c_ldct2+c_cxr+c_symp+c_inc+c_bx
early=early_ldct+c_cxr*s_cxr+c_symp*s_symp+c_inc*s_inc+c_bx*s_bx
yash=(c_ldct1+c_ldct2+c_cxr+c_symp)*T(.80,.88,.95)+(c_inc+c_bx)*retain   # A: camp patients mostly stay; partner patients per retention
rec("ALL lung cancers diagnosed",tot); rec("  of which stage I-II",early); rec("  treated at Yashoda",yash)

# ---------- OTHER DISEASES (camp X-ray, per 110k; LDCT incidentals) ----------
op=T(.30,.45,.60)
for k,(a,b,c) in {"Cardiomegaly -> cardiology":(.03,.05,.08),"COPD / hyperinflation -> pulmonology":(.02,.04,.06),
                  "Fibrosis / ILD pattern -> ILD clinic":(.01,.02,.03),"Effusion / consolidation -> pulm OP / IP":(.005,.01,.02)}.items():
    f=T(a,b,c); rec("X-ray finding: "+k,CAMP*f); rec("  OP visits: "+k,CAMP*f*op)
tb=CAMP*T(.002,.004,.007)+nA_symp*T(.04,.07,.10)
rec("Active TB confirmed (camp + symptomatic)",tb)
for k,(a,b,c) in {"Significant coronary calcium -> cardiology":(.15,.22,.30),"Emphysema -> COPD clinic":(.15,.25,.35),
                  "Interstitial abnormality -> ILD clinic":(.02,.04,.07),"Other (thyroid, adrenal, kidney, liver, aorta)":(.03,.05,.08)}.items():
    f=T(a,b,c); rec("LDCT incidental: "+k,L*f); rec("  OP visits: "+k,L*f*op)
smk=L1*T(.30,.50,.70); rec("Smokers joining cessation clinic",smk); rec("  quit at 6 months",smk*T(.10,.18,.25))

res={k:[float(x) for x in np.percentile(v,[10,50,90])] for k,v in out.items()}
w=max(len(k) for k in res)
for k,(a,b,c) in res.items(): print(f"{k:<{w}}  {b:>9,.0f}   ({a:,.0f} - {c:,.0f})" if b>=20 else f"{k:<{w}}  {b:>9,.1f}   ({a:,.1f} - {c:,.1f})")
res["_derived"]={"surgery":float(np.median(early*T(.55,.65,.75)*(yash/tot))),"advanced_treated":float(np.median((tot-early)*(yash/tot)*T(.6,.7,.8)))}
json.dump(res,open('/home/user/happydiwali/breatheez/model/simulation_2lakh_results.json','w'),indent=1)
