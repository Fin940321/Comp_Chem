"""
Minimal 1D kMC model of gas permeation through a single-file MOF channel
(reproducing the idea of Hsiao, Chiu, Lin, Kang, Energy Fuels 2026, 40, 17078).

Lattice: n sites (site 0 = feed side, site n-1 = permeate side), each holds at most one molecule.
Events:
  adsorption  at site 0 (if empty)            rate k_ads' = k_ads * p
  desorption  at site 0 or site n-1 (if full) rate k_des
  hop i -> i±1 (if target empty)              rate k_diff
Time step: dt = -ln(u) / k_sum   (residence-time / BKL / Gillespie algorithm)

Rate constants (308 K, 3 bar) are read from Fig. 2a of the paper.
"""
import math
import random
import sys

RATES = {  # s^-1
    "CO2": dict(k_ads_eff=1.2e9, k_des=1.04e8, k_diff=1.8e10),
    "N2":  dict(k_ads_eff=1.5e9, k_des=1.3e10, k_diff=7.9e10),
}
LAMBDA = 7.72e-10  # m, hop length = c-axis length of the unit cell


def run(gas="CO2", n=20, t_equil=2e-6, t_prod=10e-6, seed=1):
    r = RATES[gas]
    ka, kd, kh = r["k_ads_eff"], r["k_des"], r["k_diff"]
    rng = random.Random(seed)
    occ = [0] * n
    t = 0.0
    occ_time = [0.0] * n      # time-weighted occupancy
    n_perm = 0                # molecules leaving at the permeate side (production only)
    t_end = t_equil + t_prod

    while t < t_end:
        # 1) list all allowed events and their rates
        events = []
        if occ[0] == 0:
            events.append(("ads", 0, ka))
        else:
            events.append(("des", 0, kd))
        if occ[n - 1] == 1:
            events.append(("des", n - 1, kd))
        for i in range(n):
            if occ[i]:
                if i > 0 and not occ[i - 1]:
                    events.append(("hop", (i, i - 1), kh))
                if i < n - 1 and not occ[i + 1]:
                    events.append(("hop", (i, i + 1), kh))
        k_sum = sum(e[2] for e in events)

        # 2) advance the clock: dt = -ln(u)/k_sum
        dt = -math.log(1.0 - rng.random()) / k_sum
        if t >= t_equil:
            for i in range(n):
                if occ[i]:
                    occ_time[i] += dt
        t += dt

        # 3) choose one event with probability k_j / k_sum
        x = rng.random() * k_sum
        acc = 0.0
        for kind, where, k in events:
            acc += k
            if x < acc:
                break
        # 4) execute it
        if kind == "ads":
            occ[0] = 1
        elif kind == "des":
            occ[where] = 0
            if where == n - 1 and t >= t_equil:
                n_perm += 1
        else:
            a, b = where
            occ[a], occ[b] = 0, 1

    theta = [x / t_prod for x in occ_time]
    flux = n_perm / t_prod                      # molecules per channel per second
    theta_eq = ka / (ka + kd)                   # Langmuir equilibrium coverage
    return theta, flux, theta_eq


if __name__ == "__main__":
    gas = sys.argv[1] if len(sys.argv) > 1 else "CO2"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    theta, flux, theta_eq = run(gas, n)
    print(f"{gas}, n = {n} sites ({n*LAMBDA*1e9:.1f} nm)")
    print(f"equilibrium coverage theta* = {theta_eq:.3f}")
    print(f"theta(feed site)     = {theta[0]:.3f}   theta1/theta* = {theta[0]/theta_eq:.2f}")
    print(f"theta(permeate site) = {theta[-1]:.3f}  (solution-diffusion assumes 0)")
    print(f"flux = {flux:.3e} molecules/channel/s")
    print("profile:", " ".join(f"{x:.2f}" for x in theta))
