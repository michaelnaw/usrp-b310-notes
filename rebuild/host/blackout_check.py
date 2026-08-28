# Replicates uhd/host/lib/usrp/b300/b300_experts.hpp:29-54 (rflo_frequency_allowed)
# and :56-86 (avoid_blackout_frequencies) in Python, to identify which m-value
# triggers each unit-test frequency and to cross-check the test's own comments.
MIN_DIST = 1e6
STEP = 1e3
MS = [2,4,6,8,10,12]

def nearest(freq, mcr):
    sr = (mcr*12)*(2.0/5.0)
    out = []
    for m in MS:
        i = round(2*m*(freq/sr))
        # C++ std::round: half away from zero; python round: banker's. adjust:
        import math
        x = 2*m*(freq/sr)
        i = math.floor(x+0.5) if x>=0 else math.ceil(x-0.5)
        nb = i*(sr/(2*m))
        out.append((m, sr/(2*m), nb, abs(freq-nb)))
    return sr, out

def allowed(freq, mcr):
    sr, out = nearest(freq, mcr)
    return all(d >= MIN_DIST for (_,_,_,d) in out)

def avoid(freq, mcr, lo_lo=450e6, lo_hi=7.125e9):
    if allowed(freq,mcr): return freq
    up = down = freq
    while True:
        if up < lo_hi:
            up += STEP
            if allowed(up,mcr): return up
        if down > lo_lo:
            down -= STEP
            if allowed(down,mcr): return down
        if not (((up-freq) < 1e6 and up < lo_hi) or ((freq-down) < 1e6 and down > lo_lo)):
            raise RuntimeError("no allowed freq")

for (f,mcr) in [(802e6,125e6),(490e6,125e6),(750e6,125e6),(562.5e6,125e6),(1125e6,125e6),
                (750.5e6,125e6),(749.5e6,125e6),(751e6,125e6),(749e6,125e6),
                (737.28e6,122.88e6),(739.28e6,122.88e6)]:
    sr,out = nearest(f,mcr)
    hits = [(m,g) for (m,g,nb,d) in out if d < MIN_DIST]
    print(f"freq={f/1e6:9.3f} MHz  mcr={mcr/1e6:7.2f}  LBADC sr={sr/1e6:8.3f} MHz  allowed={allowed(f,mcr)}  violating m (grid MHz)={[(m, g/1e6) for m,g in hits]}")
print()
for (f,mcr) in [(802e6,125e6),(750e6,125e6),(562.5e6,125e6),(737.28e6,122.88e6)]:
    print(f"avoid({f/1e6} MHz, mcr={mcr/1e6}) = {avoid(f,mcr)/1e6} MHz")
print()
print("grids at 125 MHz MCR (LBADC 600 MHz):", [(m, 600e6/(2*m)/1e6) for m in MS])
print("grids at 122.88 MHz MCR (LBADC 589.824 MHz):", [(m, 589.824e6/(2*m)/1e6) for m in MS])
print("DAC-rate grids the TEST COMMENTS use at 125 MHz (1500 MHz):", [(m, 1500e6/(2*m)/1e6) for m in MS])
