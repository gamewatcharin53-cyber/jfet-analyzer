"""JFET Analyzer - Lab 05 demo (Transfer Characteristic + Self-Bias).

Run from project root:
    python main.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from src.jfet_model import transfer_curve
from src.self_bias import solve_self_bias


# ===== Default inputs (edit these values for validation cases) =====
# Transfer
IDSS_MA = 8.0   # mA
VP_V = -4.0     # V (N-channel, VP = VGS(off) < 0)
VGS_START_V = -4.0  # V
VGS_END_V = 0.0     # V
VGS_STEP_V = 0.5    # V

# Self-bias (normal case)
VDD_V = 15.0    # V
RD_KOHM = 2.0   # kOhm
RS_KOHM = 1.0   # kOhm

OUTPUT_PLOT = Path("outputs/transfer_curve.png")


def print_transfer_table(points: list[dict]) -> None:
    print("=== JFET Transfer Characteristic (N-channel) ===")
    print(f"IDSS = {IDSS_MA} mA, VP = {VP_V} V")
    print()
    print(f"{'VGS (V)':>10} {'ID (mA)':>12} {'Status':>10}")
    print("-" * 36)
    for p in points:
        id_text = "-" if p["id_ma"] is None else f"{p['id_ma']:.4f}"
        print(f"{p['vgs_v']:>10.2f} {id_text:>12} {p['status']:>10}")
    print()


def save_transfer_plot(points: list[dict], output_path: Path, qpoint: dict | None = None, rs_kohm: float | None = None) -> None:
    valid_points = [p for p in points if p["id_ma"] is not None]
    vgs = [p["vgs_v"] for p in valid_points]
    ids = [p["id_ma"] for p in valid_points]

    plt.figure(figsize=(7.2, 4.8))
    plt.plot(vgs, ids, marker="o", linewidth=2, color="#1d638b", label="Shockley curve")

    if rs_kohm is not None and rs_kohm > 0:
        line_vgs = [vgs[0], 0.0] if vgs else [-4.0, 0.0]
        line_id = [-(v / rs_kohm) for v in line_vgs]
        plt.plot(line_vgs, line_id, "--", color="#0c8078", linewidth=1.8, label=f"Self-bias line: VGS = -ID*RS (RS={rs_kohm:g} kOhm)")

    if qpoint and qpoint.get("idq_ma") is not None and qpoint.get("vgsq_v") is not None:
        q_vgs = qpoint["vgsq_v"]
        q_id = qpoint["idq_ma"]
        plt.scatter([q_vgs], [q_id], color="#c0392b", s=80, zorder=5, label=f"Q-point ({q_vgs:.3g} V, {q_id:.3g} mA)")
        plt.annotate(
            f"Q ({q_vgs:.3g}V, {q_id:.3g}mA)",
            xy=(q_vgs, q_id),
            xytext=(q_vgs + 0.35, q_id + 0.5),
            arrowprops=dict(arrowstyle="->", color="#c0392b"),
            color="#c0392b",
            fontweight="bold",
        )

    plt.title("N-channel JFET Transfer Characteristic")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()
    print(f"Saved transfer curve plot: {output_path}")
    print()


def print_self_bias_result(result: dict) -> None:
    print("=== Self-Bias Q-Point (N-channel JFET) ===")
    print(
        f"Inputs: VDD={VDD_V} V, RD={RD_KOHM} kOhm, RS={RS_KOHM} kOhm, "
        f"IDSS={IDSS_MA} mA, VP={VP_V} V"
    )
    print(f"Status: {result['status']}")
    if result["idq_ma"] is not None:
        print(f"IDQ  = {result['idq_ma']:.6g} mA")
        print(f"VGSQ = {result['vgsq_v']:.6g} V")
        print(f"VDS  = {result['vds_v']:.6g} V")
    print(f"Note: {result['message']}")
    print()


def main() -> None:
    points = transfer_curve(
        idss_ma=IDSS_MA,
        vp_v=VP_V,
        vgs_start_v=VGS_START_V,
        vgs_end_v=VGS_END_V,
        step_v=VGS_STEP_V,
    )
    print_transfer_table(points)

    result = solve_self_bias(
        vdd_v=VDD_V,
        rd_kohm=RD_KOHM,
        rs_kohm=RS_KOHM,
        idss_ma=IDSS_MA,
        vp_v=VP_V,
    )
    save_transfer_plot(points, OUTPUT_PLOT, qpoint=result, rs_kohm=RS_KOHM)

    # Quick reference checks (from lab examples)
    print("Reference checks:")
    for vgs in (0.0, -2.0, -4.0):
        point = next((p for p in points if abs(p["vgs_v"] - vgs) < 1e-9), None)
        if point and point["id_ma"] is not None:
            print(f"  VGS={vgs:>5.1f} V -> ID={point['id_ma']:.4f} mA")
    print()

    print_self_bias_result(result)


if __name__ == "__main__":
    main()
