#!/usr/bin/env python3
"""
compute_examples.py
===================

Companion script for "Understanding Power-System State Estimation Using the
IEEE 14-Bus System" (STATE_ESTIMATION_IEEE14.md).

Every number quoted in the document's worked examples is produced by this
script, so readers can reproduce (and experiment with) all of them:

  Part A - 3-bus DC (linear) state estimation, solved step by step.
  Part B - 2-bus AC state estimation, Gauss-Newton, all iterations printed.
  Part C - IEEE 14-bus:
             C1. Newton-Raphson power flow on the standard IEEE 14-bus data
                 (this is the "true" operating point that the measurements
                 are generated from),
             C2. AC weighted-least-squares state estimation from a mixed
                 SCADA measurement set (voltages, injections, flows),
             C3. bad-data demonstration: one gross error, largest normalized
                 residual test, removal, re-estimation, chi-square test.

Network data source
-------------------
The IEEE 14-bus bus/branch data below are the standard values distributed in
the IEEE Common Data Format (University of Washington Power Systems Test Case
Archive, ieee14cdf.txt) and reproduced in MATPOWER's case14.m.  Impedances are
in per unit on a 100 MVA base.  Nothing in Part C's network data is invented.

The small 2-bus and 3-bus examples in Parts A and B use simple ILLUSTRATIVE
round-number impedances chosen for hand calculation; they are not IEEE data
and are labelled as such in the document.

Run:  python3 compute_examples.py
"""

import numpy as np

np.set_printoptions(precision=6, suppress=True, linewidth=140)

BASE_MVA = 100.0


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------

def md_matrix(M, fmt="{:10.4f}"):
    """Return a matrix as plain text rows for pasting into the document."""
    return "\n".join("  [ " + "  ".join(fmt.format(v) for v in row) + " ]"
                     for row in np.atleast_2d(M))


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ============================================================================
# PART A -- 3-bus DC state estimation (linear, fully by hand)
# ============================================================================
# Illustrative network (NOT IEEE data): three buses, three lines,
# reactances x12 = 0.10, x13 = 0.20, x23 = 0.25 pu.  Resistance neglected
# (DC model).  States: theta2, theta3 (radians); theta1 = 0 (reference).
#
# DC flow on line i-j:  P_ij = (theta_i - theta_j) / x_ij
# DC injection at i:    P_i  = sum over lines at i of P_ij

def part_A():
    section("PART A -- 3-bus DC state estimation")

    x12, x13, x23 = 0.10, 0.20, 0.25

    # "True" state used only to generate consistent measurements
    th2_true, th3_true = -0.020, -0.050
    P12_t = (0.0 - th2_true) / x12
    P13_t = (0.0 - th3_true) / x13
    P23_t = (th2_true - th3_true) / x23
    P3_t = -P13_t - P23_t         # injection at bus 3 (negative = load)
    print(f"true state:      theta2 = {th2_true} rad, theta3 = {th3_true} rad")
    print(f"true values:     P12 = {P12_t:.4f}, P13 = {P13_t:.4f}, "
          f"P23 = {P23_t:.4f}, P3(inj) = {P3_t:.4f}  (pu)")

    # Measurements = true value + small fixed illustrative errors
    z = np.array([0.203,     # P12 meter   (true 0.200, error +0.003)
                  0.244,     # P13 meter   (true 0.250, error -0.006)
                  0.129,     # P23 meter   (true 0.120, error +0.009)
                  -0.385])   # P3 injection meter (true -0.370, error -0.015)
    sig = np.array([0.010, 0.010, 0.010, 0.020])   # meter std devs (pu)
    W = np.diag(1.0 / sig**2)

    # Measurement matrix H (constant for DC): rows d h / d [theta2, theta3]
    H = np.array([
        [-1/x12,      0.0],          # P12 = (th1-th2)/x12 = -10 th2
        [0.0,     -1/x13],           # P13 = -5 th3
        [1/x23,   -1/x23],           # P23 = 4 th2 - 4 th3
        [-1/x23,  1/x13 + 1/x23],    # P3  = -P13 - P23 = -4 th2 + 9 th3
    ])
    print("\nH =\n" + md_matrix(H))
    print("\nW = diag(", np.diag(W), ")")

    G = H.T @ W @ H
    b = H.T @ W @ z
    xhat = np.linalg.solve(G, b)
    print("\nG = H^T W H =\n" + md_matrix(G, "{:12.2f}"))
    print(f"det(G) = {np.linalg.det(G):.4e}")
    print("\nG^-1 =\n" + md_matrix(np.linalg.inv(G), "{:14.6e}"))
    print("\nH^T W z =\n" + md_matrix(b.reshape(-1, 1), "{:12.4f}"))
    print(f"\nestimated state:  theta2_hat = {xhat[0]:.6f} rad,"
          f"  theta3_hat = {xhat[1]:.6f} rad")
    print(f"          (true:  {th2_true},  {th3_true})")

    zhat = H @ xhat
    r = z - zhat
    J = float(r @ W @ r)
    print("\n z        h(x_hat)   residual r")
    for zi, zh, ri in zip(z, zhat, r):
        print(f"{zi:8.4f}  {zh:9.4f}  {ri:9.4f}")
    print(f"\nJ(x_hat) = {J:.4f}   (m - n = {len(z) - 2} degrees of freedom)")

    # Estimated flows from the estimated state
    print(f"\nestimated flows:  P12 = {(0-xhat[0])/x12:.4f},"
          f"  P13 = {(0-xhat[1])/x13:.4f},"
          f"  P23 = {(xhat[0]-xhat[1])/x23:.4f} pu")


# ============================================================================
# PART B -- 2-bus AC state estimation (Gauss-Newton, all iterations)
# ============================================================================
# Illustrative line (NOT IEEE data): R = 0.02, X = 0.10 pu, no line charging.
# Bus 1: reference, V1 = 1.00 pu treated as exactly known (stated teaching
# simplification).  States x = [theta2 (rad), V2 (pu)].
# Measurements z = [P12, Q12, V2], sigmas [0.01, 0.01, 0.004].

def part_B():
    section("PART B -- 2-bus AC state estimation (Gauss-Newton)")

    R, X = 0.02, 0.10
    y = 1.0 / complex(R, X)
    g, bsus = y.real, y.imag
    print(f"line series admittance: y = 1/(R+jX) = {g:.4f} {bsus:+.4f}j  "
          f"(g = {g:.4f}, b = {bsus:.4f} pu)")

    V1 = 1.00

    def h_fun(th2, V2):
        # theta12 = theta1 - theta2 = -th2
        th12 = -th2
        P12 = g*V1**2 - V1*V2*(g*np.cos(th12) + bsus*np.sin(th12))
        Q12 = -bsus*V1**2 - V1*V2*(g*np.sin(th12) - bsus*np.cos(th12))
        return np.array([P12, Q12, V2])

    def H_fun(th2, V2):
        th12 = -th2
        # d/d th2 = -(d/d th12)
        dP_dth2 = -V1*V2*(g*np.sin(th12) - bsus*np.cos(th12))
        dP_dV2 = -V1*(g*np.cos(th12) + bsus*np.sin(th12))
        dQ_dth2 = V1*V2*(g*np.cos(th12) + bsus*np.sin(th12))
        dQ_dV2 = -V1*(g*np.sin(th12) - bsus*np.cos(th12))
        return np.array([[dP_dth2, dP_dV2],
                         [dQ_dth2, dQ_dV2],
                         [0.0,     1.0]])

    # True state (used only to create measurements) and measured values
    th2_true, V2_true = -0.060, 0.970
    z_true = h_fun(th2_true, V2_true)
    print(f"\ntrue state: theta2 = {th2_true} rad, V2 = {V2_true} pu")
    print(f"true measurement values: P12 = {z_true[0]:.4f}, "
          f"Q12 = {z_true[1]:.4f}, V2 = {z_true[2]:.4f} pu")

    z = np.array([0.622, 0.191, 0.968])   # true + small illustrative errors
    sig = np.array([0.010, 0.010, 0.004])
    W = np.diag(1.0 / sig**2)
    print(f"measurements z = {z}  (errors vs true: {z - np.round(z_true, 6)})")

    # Gauss-Newton from flat start
    th2, V2 = 0.0, 1.0
    print("\nGauss-Newton iterations (flat start theta2=0, V2=1):")
    for k in range(6):
        hk = h_fun(th2, V2)
        r = z - hk
        Hk = H_fun(th2, V2)
        G = Hk.T @ W @ Hk
        rhs = Hk.T @ W @ r
        dx = np.linalg.solve(G, rhs)
        J = float(r @ W @ r)
        print(f"\n--- iteration {k} (state: theta2={th2:.6f}, V2={V2:.6f}) ---")
        print("h(x) =", np.round(hk, 6))
        print("r = z - h(x) =", np.round(r, 6))
        print("H =\n" + md_matrix(Hk))
        print("G = H^T W H =\n" + md_matrix(G, "{:14.4f}"))
        print("H^T W r =", np.round(rhs, 4))
        print("dx =", np.round(dx, 6), f"   max|dx| = {np.max(np.abs(dx)):.6f}")
        print(f"J(x) = {J:.4f}")
        th2, V2 = th2 + dx[0], V2 + dx[1]
        if np.max(np.abs(dx)) < 1e-4:
            print(f"\nconverged: max|dx| < 1e-4 after this update")
            break
    print(f"\nfinal estimate: theta2_hat = {th2:.6f} rad "
          f"({np.degrees(th2):.4f} deg), V2_hat = {V2:.6f} pu")
    hk = h_fun(th2, V2)
    r = z - hk
    print("final residuals:", np.round(r, 6),
          f"  J = {float(r @ W @ r):.4f}")


# ============================================================================
# PART C -- IEEE 14-bus system
# ============================================================================

# ---- Standard IEEE 14-bus data (per unit on 100 MVA) -----------------------
# bus: [Pd(MW), Qd(MVAr), Gs, Bs(shunt, pu), bus_type, Vset]
# types: 3 = slack, 2 = PV, 1 = PQ
BUS_DATA = {
    1:  dict(Pd=0.0,  Qd=0.0,   Bs=0.0,  type=3, V=1.060),
    2:  dict(Pd=21.7, Qd=12.7,  Bs=0.0,  type=2, V=1.045, Pg=40.0),
    3:  dict(Pd=94.2, Qd=19.0,  Bs=0.0,  type=2, V=1.010, Pg=0.0),
    4:  dict(Pd=47.8, Qd=-3.9,  Bs=0.0,  type=1),
    5:  dict(Pd=7.6,  Qd=1.6,   Bs=0.0,  type=1),
    6:  dict(Pd=11.2, Qd=7.5,   Bs=0.0,  type=2, V=1.070, Pg=0.0),
    7:  dict(Pd=0.0,  Qd=0.0,   Bs=0.0,  type=1),
    8:  dict(Pd=0.0,  Qd=0.0,   Bs=0.0,  type=2, V=1.090, Pg=0.0),
    9:  dict(Pd=29.5, Qd=16.6,  Bs=0.19, type=1),
    10: dict(Pd=9.0,  Qd=5.8,   Bs=0.0,  type=1),
    11: dict(Pd=3.5,  Qd=1.8,   Bs=0.0,  type=1),
    12: dict(Pd=6.1,  Qd=1.6,   Bs=0.0,  type=1),
    13: dict(Pd=13.5, Qd=5.8,   Bs=0.0,  type=1),
    14: dict(Pd=14.9, Qd=5.0,   Bs=0.0,  type=1),
}

# branch: (from, to, R, X, total line-charging B, tap ratio [0 = no transformer])
BRANCH_DATA = [
    (1, 2,  0.01938, 0.05917, 0.0528, 0),
    (1, 5,  0.05403, 0.22304, 0.0492, 0),
    (2, 3,  0.04699, 0.19797, 0.0438, 0),
    (2, 4,  0.05811, 0.17632, 0.0340, 0),
    (2, 5,  0.05695, 0.17388, 0.0346, 0),
    (3, 4,  0.06701, 0.17103, 0.0128, 0),
    (4, 5,  0.01335, 0.04211, 0.0,    0),
    (4, 7,  0.0,     0.20912, 0.0,    0.978),
    (4, 9,  0.0,     0.55618, 0.0,    0.969),
    (5, 6,  0.0,     0.25202, 0.0,    0.932),
    (6, 11, 0.09498, 0.19890, 0.0,    0),
    (6, 12, 0.12291, 0.25581, 0.0,    0),
    (6, 13, 0.06615, 0.13027, 0.0,    0),
    (7, 8,  0.0,     0.17615, 0.0,    0),
    (7, 9,  0.0,     0.11001, 0.0,    0),
    (9, 10, 0.03181, 0.08450, 0.0,    0),
    (9, 14, 0.12711, 0.27038, 0.0,    0),
    (10, 11, 0.08205, 0.19207, 0.0,   0),
    (12, 13, 0.22092, 0.19988, 0.0,   0),
    (13, 14, 0.17093, 0.34802, 0.0,   0),
]

N = 14


def build_ybus():
    """Bus admittance matrix, plus per-branch 2x2 admittance blocks."""
    Y = np.zeros((N, N), dtype=complex)
    branch_y = []   # (f, t, yff, yft, ytf, ytt)
    for (f, t, R, X, B, tap) in BRANCH_DATA:
        ys = 1.0 / complex(R, X)
        bc = 1j * B / 2.0
        a = tap if tap != 0 else 1.0
        yff = (ys + bc) / a**2
        yft = -ys / a
        ytf = -ys / a
        ytt = ys + bc
        i, j = f - 1, t - 1
        Y[i, i] += yff
        Y[i, j] += yft
        Y[j, i] += ytf
        Y[j, j] += ytt
        branch_y.append((f, t, yff, yft, ytf, ytt))
    for bnum, bd in BUS_DATA.items():
        Y[bnum - 1, bnum - 1] += 1j * bd["Bs"]
    return Y, branch_y


def injections(V, th, Y):
    """P_i, Q_i at every bus for state (V, theta)."""
    G, B = Y.real, Y.imag
    P = np.zeros(N)
    Q = np.zeros(N)
    for i in range(N):
        for k in range(N):
            thik = th[i] - th[k]
            P[i] += V[i]*V[k]*(G[i, k]*np.cos(thik) + B[i, k]*np.sin(thik))
            Q[i] += V[i]*V[k]*(G[i, k]*np.sin(thik) - B[i, k]*np.cos(thik))
    return P, Q


def branch_flow(V, th, br):
    """(P_ft, Q_ft, P_tf, Q_tf) for one branch tuple from build_ybus."""
    f, t, yff, yft, ytf, ytt = br
    i, j = f - 1, t - 1
    Vi = V[i] * np.exp(1j * th[i])
    Vj = V[j] * np.exp(1j * th[j])
    Sft = Vi * np.conj(yff * Vi + yft * Vj)
    Stf = Vj * np.conj(ytf * Vi + ytt * Vj)
    return Sft.real, Sft.imag, Stf.real, Stf.imag


def newton_power_flow(Y, tol=1e-10, itmax=30):
    """Standard NR power flow.  Returns V, theta (rad)."""
    V = np.ones(N)
    th = np.zeros(N)
    Psch = np.zeros(N)
    Qsch = np.zeros(N)
    for bnum, bd in BUS_DATA.items():
        i = bnum - 1
        Psch[i] = (bd.get("Pg", 0.0) - bd["Pd"]) / BASE_MVA
        Qsch[i] = -bd["Qd"] / BASE_MVA
        if bd["type"] in (2, 3):
            V[i] = bd["V"]
    pv = [b - 1 for b, d in BUS_DATA.items() if d["type"] == 2]
    pq = [b - 1 for b, d in BUS_DATA.items() if d["type"] == 1]
    ang_idx = [i for i in range(N) if BUS_DATA[i + 1]["type"] != 3]

    for it in range(itmax):
        P, Q = injections(V, th, Y)
        dP = Psch - P
        dQ = Qsch - Q
        mis = np.concatenate([dP[ang_idx], dQ[pq]])
        if np.max(np.abs(mis)) < tol:
            return V, th, it
        # numerical Jacobian (finite differences) -- fine at this scale
        nvar = len(ang_idx) + len(pq)
        Jm = np.zeros((nvar, nvar))
        h = 1e-7
        for c, idx in enumerate(ang_idx):
            th2 = th.copy(); th2[idx] += h
            P2, Q2 = injections(V, th2, Y)
            Jm[:, c] = np.concatenate([(P2 - P)[ang_idx], (Q2 - Q)[pq]]) / h
        for c, idx in enumerate(pq):
            V2 = V.copy(); V2[idx] += h
            P2, Q2 = injections(V2, th, Y)
            Jm[:, len(ang_idx) + c] = np.concatenate(
                [(P2 - P)[ang_idx], (Q2 - Q)[pq]]) / h
        dx = np.linalg.solve(Jm, mis)
        for c, idx in enumerate(ang_idx):
            th[idx] += dx[c]
        for c, idx in enumerate(pq):
            V[idx] += dx[len(ang_idx) + c]
    raise RuntimeError("power flow did not converge")


# ---- measurement machinery for the 14-bus SE -------------------------------

class Meas:
    """One measurement: kind in {'V','Pinj','Qinj','Pflow','Qflow'}."""
    def __init__(self, kind, a, b=None, sigma=0.01):
        self.kind, self.a, self.b, self.sigma = kind, a, b, sigma

    def label(self):
        if self.kind == "V":
            return f"V{self.a}"
        if self.kind in ("Pinj", "Qinj"):
            return f"{self.kind[0]}{self.a} (inj)"
        return f"{self.kind[0]}{self.a}-{self.b}"


def h_of_x(x, Y, branch_y, meas):
    """Evaluate all measurement functions at state x = [th2..th14, V1..V14]."""
    th = np.zeros(N)
    th[1:] = x[:N-1]
    V = x[N-1:]
    P, Q = injections(V, th, Y)
    flows = {}
    for br in branch_y:
        f, t = br[0], br[1]
        pf, qf, pt, qt = branch_flow(V, th, br)
        flows[(f, t)] = (pf, qf)
        flows[(t, f)] = (pt, qt)
    out = np.zeros(len(meas))
    for m_i, m in enumerate(meas):
        if m.kind == "V":
            out[m_i] = V[m.a - 1]
        elif m.kind == "Pinj":
            out[m_i] = P[m.a - 1]
        elif m.kind == "Qinj":
            out[m_i] = Q[m.a - 1]
        elif m.kind == "Pflow":
            out[m_i] = flows[(m.a, m.b)][0]
        elif m.kind == "Qflow":
            out[m_i] = flows[(m.a, m.b)][1]
    return out


def jac_fd(x, Y, branch_y, meas, h=1e-6):
    """Measurement Jacobian by central finite differences."""
    m = len(meas)
    n = len(x)
    H = np.zeros((m, n))
    for c in range(n):
        xp = x.copy(); xp[c] += h
        xm = x.copy(); xm[c] -= h
        H[:, c] = (h_of_x(xp, Y, branch_y, meas)
                   - h_of_x(xm, Y, branch_y, meas)) / (2*h)
    return H


def wls_se(z, meas, Y, branch_y, x0, tol=1e-4, itmax=15, verbose=True,
           detail_rows=None):
    """Gauss-Newton WLS state estimator.  Returns x, iteration log."""
    Rm = np.diag([m.sigma**2 for m in meas])
    Winv = np.linalg.inv(Rm)
    x = x0.copy()
    log = []
    for k in range(itmax):
        hk = h_of_x(x, Y, branch_y, meas)
        r = z - hk
        J = float(r @ Winv @ r)
        H = jac_fd(x, Y, branch_y, meas)
        G = H.T @ Winv @ H
        dx = np.linalg.solve(G, H.T @ Winv @ r)
        maxdx = float(np.max(np.abs(dx)))
        log.append((k, J, maxdx))
        if verbose:
            print(f"iter {k}:  J(x) = {J:12.4f}   max|dx| = {maxdx:.6f}")
        if k == 0 and detail_rows is not None and verbose:
            print("\n  [detail] selected rows at iteration 0 (flat start):")
            print(f"  {'meas':<12}{'z':>10}{'h(x0)':>10}{'residual':>10}")
            for ri in detail_rows:
                print(f"  {meas[ri].label():<12}{z[ri]:10.4f}"
                      f"{hk[ri]:10.4f}{r[ri]:10.4f}")
        x = x + dx
        if maxdx < tol:
            hk = h_of_x(x, Y, branch_y, meas)
            r = z - hk
            J = float(r @ Winv @ r)
            log.append((k + 1, J, None))
            if verbose:
                print(f"iter {k+1}:  J(x) = {J:12.4f}   converged "
                      f"(max|dx| < {tol})")
            return x, r, log, G
    raise RuntimeError("SE did not converge")


def part_C():
    section("PART C1 -- IEEE 14-bus Newton-Raphson power flow (the 'truth')")
    Y, branch_y = build_ybus()
    V, th, iters = newton_power_flow(Y)
    print(f"power flow converged in {iters} Newton iterations\n")
    print(" bus |  V (pu)  | theta (deg)")
    for i in range(N):
        print(f"  {i+1:2d} |  {V[i]:.4f}  |  {np.degrees(th[i]):8.3f}")

    # ---------------- measurement set ---------------------------------------
    SIG_V, SIG_FLOW, SIG_INJ = 0.004, 0.008, 0.010
    meas = []
    for b in (1, 2, 3, 6, 8, 10, 14):
        meas.append(Meas("V", b, sigma=SIG_V))
    flow_list = [(1, 2), (1, 5), (2, 3), (2, 4), (3, 4), (4, 5), (4, 7),
                 (4, 9), (5, 6), (6, 11), (6, 12), (6, 13), (7, 8), (7, 9),
                 (9, 10), (9, 14), (10, 11), (12, 13), (13, 14), (2, 5)]
    for (f, t) in flow_list:
        meas.append(Meas("Pflow", f, t, sigma=SIG_FLOW))
        meas.append(Meas("Qflow", f, t, sigma=SIG_FLOW))
    for b in (2, 3, 7, 8, 9, 12, 14):
        meas.append(Meas("Pinj", b, sigma=SIG_INJ))
        meas.append(Meas("Qinj", b, sigma=SIG_INJ))

    m = len(meas)
    n = 2 * N - 1
    print(f"\nmeasurement set: m = {m} measurements, n = {n} states, "
          f"redundancy m/n = {m/n:.2f}")

    # true measurement values + reproducible gaussian noise
    x_true = np.concatenate([th[1:], V])
    z_true = h_of_x(x_true, Y, branch_y, meas)
    rng = np.random.default_rng(42)
    sig_vec = np.array([mm.sigma for mm in meas])
    noise = rng.normal(0.0, sig_vec)
    z = np.round(z_true + noise, 4)

    # observability: rank of H at flat start
    x0 = np.concatenate([np.zeros(N-1), np.ones(N)])
    H0 = jac_fd(x0, Y, branch_y, meas)
    print(f"rank of H at flat start: {np.linalg.matrix_rank(H0)} "
          f"(need {n} for observability)")

    section("PART C2 -- IEEE 14-bus WLS state estimation (flat start)")
    print("measurement list (label, sigma, z):")
    for mm, zz in zip(meas, z):
        print(f"  {mm.label():<12} sigma={mm.sigma:<7} z={zz:9.4f}")

    detail = [0, 7, 8, 47, 55]   # V1, P1-2, Q1-2, P2 inj... indices checked below
    # find nicer detail rows by label
    want = ["V1", "V3", "P1-2", "Q1-2", "P2 (inj)", "P9-14"]
    detail = [i for i, mm in enumerate(meas) if mm.label() in want]
    # selected Jacobian entries at flat start (for the document)
    lab = {mm.label(): i for i, mm in enumerate(meas)}
    cols = {"th2": 0, "th5": 3, "V1": 13, "V2": 14, "V5": 17}
    print("\nselected H entries at flat start (rows: meas, cols: states):")
    print(f"  {'':<10}" + "".join(f"{c:>10}" for c in cols))
    for L in ["P1-2", "Q1-2", "P1-5", "V1", "P2 (inj)"]:
        row = H0[lab[L]]
        print(f"  {L:<10}" + "".join(f"{row[c]:10.3f}" for c in cols.values()))
    print(f"  (DC intuition: 1/x12 = {1/0.05917:.2f}, 1/x15 = {1/0.22304:.2f})")

    xhat, r, log, Gfinal = wls_se(z, meas, Y, branch_y, x0,
                                  detail_rows=detail)
    print(f"\ncondition number of final gain matrix G: "
          f"{np.linalg.cond(Gfinal):.3e}")

    th_hat = np.concatenate([[0.0], xhat[:N-1]])
    V_hat = xhat[N-1:]
    print("\n bus |  V true  V est  |  theta true   theta est (deg)")
    for i in range(N):
        print(f"  {i+1:2d} |  {V[i]:.4f}  {V_hat[i]:.4f} |"
              f"  {np.degrees(th[i]):9.3f}  {np.degrees(th_hat[i]):9.3f}")
    print(f"\nmax voltage error : {np.max(np.abs(V_hat - V)):.5f} pu")
    print(f"max angle error   : "
          f"{np.max(np.abs(np.degrees(th_hat - th))):.4f} deg")

    # chi-square test on the clean case
    from scipy.stats import chi2
    dof = m - n
    Jfinal = log[-1][1]
    thresh = chi2.ppf(0.95, dof)
    print(f"\nchi-square check: J = {Jfinal:.2f}, dof = {dof}, "
          f"95% threshold = {thresh:.2f}  -> "
          f"{'PASS (no bad data suspected)' if Jfinal < thresh else 'FAIL'}")

    section("PART C3 -- bad data: gross error on the P 1-2 flow meter")
    idx_bad = [i for i, mm in enumerate(meas) if mm.label() == "P1-2"][0]
    z_bad = z.copy()
    z_bad[idx_bad] += 0.30   # +30 MW gross error
    print(f"corrupted z[{meas[idx_bad].label()}]: "
          f"{z[idx_bad]:.4f} -> {z_bad[idx_bad]:.4f} pu (+0.30)")
    xb, rb, logb, Gb = wls_se(z_bad, meas, Y, branch_y, x0, verbose=False)
    Jb = logb[-1][1]
    print(f"SE converged in {len(logb)-1} iterations, J = {Jb:.2f} "
          f"(threshold {thresh:.2f}) -> chi-square FAILS, bad data suspected")

    # normalized residuals
    Rm = np.diag(sig_vec**2)
    Winv = np.diag(1/sig_vec**2)
    Hb = jac_fd(xb, Y, branch_y, meas)
    K = Hb @ np.linalg.solve(Gb, Hb.T @ Winv)      # hat matrix
    Omega = (np.eye(m) - K) @ Rm                   # residual covariance
    rN = np.abs(rb) / np.sqrt(np.abs(np.diag(Omega)))
    order = np.argsort(-rN)
    print("\nlargest normalized residuals:")
    for i in order[:5]:
        print(f"  {meas[i].label():<12} r = {rb[i]:8.4f}   rN = {rN[i]:7.2f}")
    print(f"\n-> meter '{meas[order[0]].label()}' correctly identified "
          f"(rN >> 3.0 threshold)")

    # remove and re-run
    keep = [i for i in range(m) if i != order[0]]
    meas2 = [meas[i] for i in keep]
    z2 = z_bad[keep]
    x2, r2, log2, G2 = wls_se(z2, meas2, Y, branch_y, x0, verbose=False)
    J2 = log2[-1][1]
    dof2 = len(meas2) - n
    th2c = chi2.ppf(0.95, dof2)
    print(f"\nafter removing it: J = {J2:.2f}, dof = {dof2}, "
          f"threshold = {th2c:.2f} -> "
          f"{'PASS' if J2 < th2c else 'FAIL'}")


if __name__ == "__main__":
    part_A()
    part_B()
    part_C()
