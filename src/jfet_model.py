"""JFET transfer characteristic model (N-channel, Shockley equation).

Units convention (used consistently across the project):
- current: mA
- voltage: V
- resistance: kOhm
"""

from __future__ import annotations


def validate_jfet_params(idss_ma: float, vp_v: float) -> None:
    """Validate JFET parameters. Raises ValueError on invalid input."""
    if idss_ma <= 0:
        raise ValueError(f"IDSS must be > 0 mA (got {idss_ma})")
    if vp_v >= 0:
        raise ValueError(
            f"VP must be < 0 V for an N-channel JFET (got {vp_v}). "
            "This project uses VP = VGS(off) < 0."
        )


def shockley_id(idss_ma: float, vp_v: float, vgs_v: float) -> dict:
    """Calculate drain current ID for one VGS value.

    Returns a dict with keys: vgs_v, id_ma, status, message.
    Status is one of: valid, cutoff, invalid.
    """
    validate_jfet_params(idss_ma, vp_v)

    if vgs_v > 0:
        return {
            "vgs_v": vgs_v,
            "id_ma": None,
            "status": "invalid",
            "message": "VGS > 0 V is outside this lab scope (N-channel Shockley model).",
        }

    if vgs_v <= vp_v:
        # At or below pinch-off: cutoff (Shockley also gives 0 at VGS == VP).
        return {
            "vgs_v": vgs_v,
            "id_ma": 0.0,
            "status": "cutoff",
            "message": "VGS <= VP: cutoff region (ID approximated as 0 mA).",
        }

    # VP < VGS <= 0: Shockley equation
    id_ma = idss_ma * (1 - (vgs_v / vp_v)) ** 2
    return {
        "vgs_v": vgs_v,
        "id_ma": id_ma,
        "status": "valid",
        "message": "Shockley model applied (VP < VGS <= 0).",
    }


def transfer_curve(
    idss_ma: float,
    vp_v: float,
    vgs_start_v: float | None = None,
    vgs_end_v: float = 0.0,
    step_v: float = 0.5,
) -> list[dict]:
    """Generate transfer-curve points from vgs_start_v to vgs_end_v.

    Default start is VP. Step is applied as a positive magnitude.
    """
    validate_jfet_params(idss_ma, vp_v)
    if step_v <= 0:
        raise ValueError(f"step_v must be > 0 (got {step_v})")
    if vgs_end_v > 0:
        raise ValueError(f"vgs_end_v must be <= 0 V for this model (got {vgs_end_v})")

    start = vp_v if vgs_start_v is None else vgs_start_v
    if start < vp_v:
        raise ValueError(f"vgs_start_v must be >= VP ({vp_v} V), got {start} V")
    if start > vgs_end_v:
        raise ValueError(f"vgs_start_v ({start}) must be <= vgs_end_v ({vgs_end_v})")

    points: list[dict] = []
    vgs = start
    # Use index-based stepping to avoid floating-point drift.
    n = int(round((vgs_end_v - start) / step_v))
    for i in range(n + 1):
        vgs = start + i * step_v
        # Clamp tiny floating-point overshoot.
        if vgs > vgs_end_v:
            vgs = vgs_end_v
        points.append(shockley_id(idss_ma, vp_v, vgs))

    # Ensure endpoint is included when step doesn't land exactly.
    if not points or abs(points[-1]["vgs_v"] - vgs_end_v) > 1e-9:
        points.append(shockley_id(idss_ma, vp_v, vgs_end_v))

    return points
