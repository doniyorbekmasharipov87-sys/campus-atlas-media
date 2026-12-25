"""Heat-pump numbers for CAE-L-20270102-HEATPUMP (CoolProp, R290 propane).  python3 cycle.py prints everything used in the film."""
import CoolProp.CoolProp as CP
FL = "R290"; K = 273.15
T_OUT, T_WATER = 0.0, 35.0          # outside air, heating-water flow temperature (degC)
T_EV, T_CD = -8.0, 40.0             # evaporating / condensing (8 K and 5 K approach)
SH, SC, ETA = 5.0, 3.0, 0.70        # superheat, subcooling, isentropic efficiency (typical, assumed)

def cycle(t_ev=T_EV, t_cd=T_CD, eta=ETA):
    pe = CP.PropsSI("P", "T", t_ev + K, "Q", 1, FL); pc = CP.PropsSI("P", "T", t_cd + K, "Q", 0, FL)
    T1 = t_ev + SH + K; h1 = CP.PropsSI("H", "T", T1, "P", pe, FL); s1 = CP.PropsSI("S", "T", T1, "P", pe, FL)
    h2s = CP.PropsSI("H", "P", pc, "S", s1, FL); h2 = h1 + (h2s - h1) / eta; T2 = CP.PropsSI("T", "P", pc, "H", h2, FL)
    T3 = t_cd - SC + K; h3 = CP.PropsSI("H", "T", T3, "P", pc, FL); h4 = h3
    x4 = CP.PropsSI("Q", "P", pe, "H", h4, FL); T4 = CP.PropsSI("T", "P", pe, "H", h4, FL)
    w, qc, qh = h2 - h1, h1 - h4, h2 - h3
    return dict(pe=pe, pc=pc, T1=T1 - K, T2=T2 - K, T3=T3 - K, T4=T4 - K, x4=x4, w=w, qc=qc, qh=qh, cop=qh / w)

if __name__ == "__main__":
    c = cycle()
    print(f"p_evap {c['pe']/1e5:.2f} bar abs   p_cond {c['pc']/1e5:.2f} bar abs   ratio {c['pc']/c['pe']:.2f}")
    print(f"T1 suction {c['T1']:.1f} C  T2 discharge {c['T2']:.1f} C  T3 liquid {c['T3']:.1f} C  T4 after valve {c['T4']:.1f} C  vapour fraction x4 {c['x4']:.3f}")
    print(f"per kg: work {c['w']/1e3:.1f} kJ  heat in {c['qc']/1e3:.1f} kJ  heat out {c['qh']/1e3:.1f} kJ  check qh-qc-w = {c['qh']-c['qc']-c['w']:.3e}")
    print(f"COP model {c['cop']:.2f}")
    m = 3.6e6 / c["w"]; print(f"refrigerant per 1 kWh of compressor work: {m:.1f} kg; heat out {m*c['qh']/3.6e6:.2f} kWh; from outside {m*c['qc']/3.6e6:.2f} kWh")
    for to in (7, 0, -7, -15):
        cc = cycle(to - 8.0, T_CD); car = (T_WATER + K) / (T_WATER - to)
        print(f"outside {to:4d} C: Carnot {car:5.2f}   model COP {cc['cop']:.2f}  ({cc['cop']/car*100:.0f} % of Carnot)")
    cp_air, rho0 = 1005.0, 1.292; Q = 3 * 3.6e6; dT = 5.0
    print(f"3 kWh from air cooled by {dT} K: {Q/(cp_air*dT):.0f} kg = {Q/(cp_air*dT)/rho0:.0f} m3 (rho 0 C = {rho0})")
    print(f"same per hour at 3 kW heat-in: {3000/(cp_air*dT)/rho0*3600:.0f} m3/h")
