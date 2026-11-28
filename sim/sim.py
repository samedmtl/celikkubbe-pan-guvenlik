# Tek eksen pan platformu: TT motor + pot geri besleme + PID + yazılım sınırı + röleli acil durdurma
# Son tasarım: 2. röle kontağı (veya 2. röle) motor hattını doğrudan keser (r2=True).
# SİMÜLASYON - parametreler varsayımdır, ölçüm değildir.
import numpy as np, json
rng=np.random.default_rng(1)
D2R=np.pi/180; R2D=180/np.pi
P=dict(R=7.5,Ke=0.0055,N=48,eta=0.6,J=3.5e-4,Tc=0.04,Ts=0.05,b=2e-3,
       Vadp=12.0,Vdrop=2.0,umax=0.5,C=220e-6,Iq=0.036,
       pot_noise=0.25,inl1=4.0,inl3=1.0,lim=90.0,vmax=60.0)
dt=1e-4; Tctrl=1e-3
def inl(th): x=(th+135)/270; return P['inl1']*np.sin(np.pi*x)+P['inl3']*np.sin(3*np.pi*x)
CAL=np.linspace(-90,90,9)
def make_cal():
    # kalibrasyon: ölçek üzerinde 9 noktada okunan gerçek açı (±0.25° okuma hatası) ile pot okuması eşlenir
    true=CAL+rng.uniform(-0.25,0.25,CAL.size); meas=true+inl(true)
    return meas,true
class Sim:
    def __init__(s,th0=0.0,cal=None,vmax=None):
        s.th=th0*D2R; s.w=0.0; s.VM=P['Vadp']; s.relay=True; s.en=True; s.u=0.0
        s.filt=s.meas_raw(); s.I=0.0; s.prev=s.filt; s.cal=cal; s.t=0.0; s.vmax=vmax or P['vmax']
        s.ref=s.read(); s.i=0.0; s.sw_alive=True; s.X=P['Vadp']
    def meas_raw(s): th=s.th*R2D; return th+inl(th)+rng.normal(0,P['pot_noise'])
    def read(s):
        m=s.filt
        if s.cal is not None: m=np.interp(m,s.cal[0],s.cal[1])
        return m
    def ctrl(s,target):
        s.filt+=0.15*(s.meas_raw()-s.filt)
        X_ok = s.X>6.0
        if not s.sw_alive: return
        if not X_ok: s.en=False; s.u=0; return
        tgt=np.clip(target,-(P['lim']-1),P['lim']-1)          # yazılım sınırı
        rem=tgt-s.ref; v=min(s.vmax,np.sqrt(2*150*abs(rem))); step=v*Tctrl; s.ref+=np.clip(rem,-step,step)
        m=s.read(); e=s.ref-m; d=(m-s.prev)/Tctrl; s.prev=m
        if abs(tgt-m)<0.25 and abs(s.ref-tgt)<1e-9: s.u=0; s.I=0; return
        s.I=np.clip(s.I+e*Tctrl,-5,5) if abs(e)<2 else 0.0
        u=0.06*e+0.4*s.I-0.0012*d
        if abs(e)>0.2: u+=np.sign(e)*0.12                # sürtünme ileri besleme
        if abs(m)>P['lim']+0.5: u=-np.sign(m)*0.15       # sınır dışına çıkarsa geri çek
        s.u=np.clip(u,-P['umax'],P['umax'])
    def phys(s):
        Vd=max(s.VM-P['Vdrop'],0)
        if s.en: i=(s.u*Vd-P['Ke']*P['N']*s.w)/P['R']
        else: i=0.0
        if s.en and s.u==0: i=-P['Ke']*P['N']*s.w/P['R']*0  # serbest
        Tm=P['eta']*P['N']*P['Ke']*i
        if abs(s.w)<1e-3 and abs(Tm)<P['Ts']: s.w=0.0
        else:
            Tf=P['Tc']*np.sign(s.w if abs(s.w)>1e-3 else Tm)+P['b']*s.w
            w2=s.w+(Tm-Tf)/P['J']*dt
            if s.w!=0 and np.sign(w2)!=np.sign(s.w) and abs(Tm)<P['Ts']: w2=0.0
            s.w=w2
        s.th+=s.w*dt; s.i=i
        if s.relay: s.VM=P['Vadp']; s.X=P['Vadp']
        else:
            s.X=0.0
            load=P['Iq']+abs(i)*abs(s.u) if s.en else P['Iq']
            s.VM=max(s.VM-load/P['C']*dt,0)
            if s.VM<4.5: s.en=False   # L298N lojiği (kart üstü 5V regülatör) düşer
    def run(s,target,T,ev=None):
        log=[]; n=int(round(Tctrl/dt)); k=0
        while s.t<T:
            if ev: ev(s)
            if k%n==0: s.ctrl(target)
            s.phys(); s.t+=dt; k+=1
            log.append((s.t,s.th*R2D,s.i,s.VM,s.X,s.u))
        return np.array(log)
def settle(target,th0,cal):
    s=Sim(th0,cal); L=s.run(target,4.0)
    return s.th*R2D, L
# ---- 1) konumlama: 20 hedef x 3 tekrar
targets=np.linspace(-80,80,20); res={}
for name in ['kalibrasyonsuz','9 noktali kalibrasyon']:
    cal=make_cal() if 'kalib' in name and 'suz' not in name else None
    errs=[]
    for tg in targets:
        rep=[]
        for r in range(3):
            th0=rng.uniform(-85,85); fin,_=settle(tg,th0,cal)
            rep.append(fin+rng.uniform(-0.25,0.25)-tg)   # ölçekten okuma hatası
        errs.append(rep)
    res[name]=np.array(errs)
# ---- 2) acil durdurma: 30 deneme, 60°/s seyirde
def estop_trial(v,sw_alive=True,tr=None,r2=False):
    tr=tr if tr is not None else rng.uniform(0.005,0.012)
    s=Sim(-80,None,vmax=v); tpress=0.8+rng.uniform(0,0.3); st={}
    def ev(s):
        if s.t>=tpress and 'p' not in st: st['p']=s.th*R2D; s.sw_alive=sw_alive
        if s.t>=tpress and s.relay: s.relay=False   # NC acil stop X hattını anında keser
        if r2 and s.t>=tpress+tr: s.en=False        # 2. röle kontağı bobin bırakınca motor hattını açar
        if s.t>tpress and 'cut' not in st and abs(s.i)<0.01: st['cut']=s.t-tpress; st['thc']=s.th*R2D
    L=s.run(80,tpress+1.5,ev)
    return st['cut']*1000, s.th*R2D-st['thc'], s.th*R2D-st['p'], L, tpress
E=[estop_trial(60) for _ in range(30)]
Ehw=[estop_trial(60,sw_alive=False) for _ in range(30)]
P['C']=470e-6
Ehw220=[estop_trial(60,sw_alive=False) for _ in range(30)]
P['C']=220e-6
speeds=[15,30,60,120]; drift={v:np.mean([abs(estop_trial(v)[1]) for _ in range(10)]) for v in speeds}
# ---- 3) sınır: 100 komut ±150° rastgele
viol=[];mx=[]; CALL=make_cal()
for k in range(100):
    tg=rng.choice([-1,1])*rng.uniform(95,150); s=Sim(rng.uniform(-60,60),CALL); L=s.run(tg,4.0)
    peak=np.max(np.abs(L[:,1])); mx.append(peak-P['lim']); viol.append(peak>P['lim']+1.0)
# ---- 2b) son tasarım: 2. röle kontağı ile, yazılım çökmüşken (30 deneme)
Ehw2=[estop_trial(60,sw_alive=False,r2=True) for _ in range(30)]
Ehw2_470=None
out=dict(
 konum={n:dict(ort_mutlak=float(np.mean(np.abs(e))),maks=float(np.max(np.abs(e))),
        tekrar_std=float(np.mean(np.std(e,axis=1))),
        tekrar_aralik=float(np.mean(np.ptp(e,axis=1)))) for n,e in res.items()},
 acil_sw_ms=[float(np.min([e[0] for e in E])),float(np.mean([e[0] for e in E])),float(np.max([e[0] for e in E]))],
 acil_hw_ms=[float(np.min([e[0] for e in Ehw])),float(np.mean([e[0] for e in Ehw])),float(np.max([e[0] for e in Ehw]))],
 acil_hw_ikinci_kontak_ms=[float(np.min([e[0] for e in Ehw2])),float(np.mean([e[0] for e in Ehw2])),float(np.max([e[0] for e in Ehw2])),int(np.sum([e[0]<=20 for e in Ehw2]))],
 acil_hw_ikinci_kontak_kayma_maks=float(np.max([abs(e[1]) for e in Ehw2])),
 acil_hw_ikinci_kontak_basistan_maks=float(np.max([abs(e[2]) for e in Ehw2])),
 acil_hw_kontaksiz_20ms_icinde=int(np.sum([e[0]<=20 for e in Ehw])),
 acil_hw_470uF_ms=[float(np.min([e[0] for e in Ehw220])),float(np.mean([e[0] for e in Ehw220])),float(np.max([e[0] for e in Ehw220]))],
 kayma60_ort=float(np.mean([abs(e[1]) for e in E])),kayma60_maks=float(np.max([abs(e[1]) for e in E])),
 basistan_sonra_toplam=float(np.mean([abs(e[2]) for e in E])),
 kayma_hiz={str(k):float(v) for k,v in drift.items()},
 sinir_ihlal=int(np.sum(viol)),sinir_asma_maks=float(np.max(mx)))
json.dump(out,open('sonuc.json','w'),indent=1,ensure_ascii=False); print(json.dumps(out,indent=1,ensure_ascii=False))
np.save('res_nocal.npy',res['kalibrasyonsuz']); np.save('res_cal.npy',res['9 noktali kalibrasyon'])
# grafik verileri
_,Ls=settle(40,-40,make_cal()); np.save('step.npy',Ls)
_st=rng.bit_generator.state
c,dr,tot,Le,tp=estop_trial(60,sw_alive=False,tr=0.008); np.save('estop.npy',Le); json.dump(dict(tp=tp,tr=0.008),open('estop_meta.json','w'))
rng.bit_generator.state=_st
c,dr,tot,Le2,tp=estop_trial(60,sw_alive=False,tr=0.008,r2=True); np.save('estop2.npy',Le2)
# ---- ham veri (CSV) ----
import csv,os
os.makedirs('veri',exist_ok=True)
with open('veri/konumlama.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['hedef_deg','tekrar','hata_kalibrasyonsuz_deg','hata_kalibrasyonlu_deg'])
    for i,tg in enumerate(targets):
        for r in range(3): w.writerow([f'{tg:.2f}',r+1,f"{res['kalibrasyonsuz'][i][r]:.3f}",f"{res['9 noktali kalibrasyon'][i][r]:.3f}"])
with open('veri/acil_durdurma.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['deneme','hiz_deg_s','kesilme_ms_yazilim_calisiyor','kayma_deg','kesilme_ms_yazilim_cokmus_ikinci_kontaksiz','kesilme_ms_yazilim_cokmus_ikinci_kontakli'])
    for k,(a,b,c2) in enumerate(zip(E,Ehw,Ehw2)): w.writerow([k+1,60,f'{a[0]:.2f}',f'{abs(a[1]):.3f}',f'{b[0]:.2f}',f'{c2[0]:.2f}'])
with open('veri/sinir.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['komut','asma_deg_90_ustu','ihlal'])
    for k,(m,v) in enumerate(zip(mx,viol)): w.writerow([k+1,f'{m:.3f}',int(v)])
