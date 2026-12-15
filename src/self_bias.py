"""Self-bias DC operating-point solver for N-channel JFET.

Units convention (consistent with jfet_model.py):
- current: mA
- voltage: V
- resistance: kOhm
"""

from __future__ import annotations

import math

from src.jfet_model import validate_jfet_params


def validate_bias_params(vdd_v: float, rd_kohm: float, rs_kohm: float) -> None:
    if vdd_v <= 0:
        raise ValueError(f"VDD must be > 0 V (got {vdd_v})")
    if rd_kohm < 0:
        raise ValueError(f"RD must be >= 0 kOhm (got {rd_kohm})")
    if rs_kohm <= 0:
        raise ValueError(f"RS must be > 0 kOhm for self-bias (got {rs_kohm})")


def _physical_root(idss_ma: float, vp_v: float, rs_kohm: float) -> dict:
    """Solve Shockley + self-bias equation and return the physical root."""
    # VGS = -ID*RS. Substitute into ID = IDSS*(1 - VGS/VP)^2:
    # ID = IDSS*(1 + ID*RS/VP)^2
    # => IDSS*a^2*ID^2 + (2*a*IDSS - 1)*ID + IDSS = 0, where a = RS/VP
    a = rs_kohm / vp_v  # dimensionless (kOhm/kOhm via V/(mA*kOhm))
    qa = idss_ma * (a ** 2)
    qb = 2 * a * idss_ma - 1
    qc = idss_ma

    roots: list[float] = []
    if abs(qa) < 1e-15:
        # Linear fallback (should not happen when params are valid).
        if abs(qb) < 1e-15:
            return {"id_ma": None, "vgs_v": None, "message": "No valid solution."}
        roots = [-qc / qb]
    else:
        disc = qb ** 2 - 4 * qa * qc
        if disc < 0:
            return {"id_ma": None, "vgs_v": None, "message": "No real root found."}
        sqrt_disc = math.sqrt(disc)
        roots = [(-qb + sqrt_disc) / (2 * qa), (-qb - sqrt_disc) / (2 * qa)]

    valid = []
    for id_ma in roots:
        vgs_v = -id_ma * rs_kohm
        # Physical for this model: VP <= VGS <= 0 and ID >= 0
        if id_ma >= -1e-9 and vp_v - 1e-9 <= vgs_v <= 1e-9:
            valid.append((id_ma, vgs_v))

    if not valid:
        details = ", ".join(
            [f"ID={r:.6g} mA, VGS={(-r*rs_kohm):.6g} V" for r in roots]
        )
        return {
            "id_ma": None,
            "vgs_v": None,
            "message": f"No physical root in range VP <= VGS <= 0 (roots: {details}).",
        }

    # If multiple roots somehow pass, choose the one with smaller |VGS| (closest to 0)
    # which is the expected self-bias operating point.
    id_ma, vgs_v = min(valid, key=lambda t: abs(t[1]))
    return {"id_ma": id_ma, "vgs_v": vgs_v, "message": "Physical root selected."}


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> dict:
    """Solve N-channel JFET self-bias operating point.

    Returns dict with keys:
      idq_ma, vgsq_v, vds_v, status, message
    """
    validate_jfet_params(idss_ma, vp_v)
    validate_bias_params(vdd_v, rd_kohm, rs_kohm)

    root = _physical_root(idss_ma, vp_v, rs_kohm)
    if root["id_ma"] is None:
        return {
            "idq_ma": None,
            "vgsq_v": None,
            "vds_v": None,
            "status": "invalid",
            "message": root["message"],
        }

    idq_ma = root["id_ma"]
    vgsq_v = root["vgs_v"]
    vds_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)

    # Saturation/pinch-off condition for N-channel JFET: VDS >= VGS - VP
    vds_min_v = vgsq_v - vp_v
    if vds_v < vds_min_v - 1e-9:
        return {
            "idq_ma": idq_ma,
            "vgsq_v": vgsq_v,
            "vds_v": vds_v,
            "status": "warning",
            "message": (
                "WARNING: model not applicable. "
                f"VDS ({vds_v:.4g} V) < VGS-VP ({vds_min_v:.4g} V); "
                "JFET may not be in saturation/pinch-off region."
            ),
        }

    return {
        "idq_ma": idq_ma,
        "vgsq_v": vgsq_v,
        "vds_v": vds_v,
        "status": "valid",
        "message": (
            f"Valid Q-point in assumed saturation region (VDS >= VGS-VP = {vds_min_v:.4g} V)."
        ),
    }
