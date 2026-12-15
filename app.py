"""Flask web app for JFET Analyzer (Lab 05).

Run:
    python -m flask --app app run
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, url_for

from src.jfet_model import transfer_curve
from src.self_bias import solve_self_bias

app = Flask(__name__)
PLOT_PATH = Path("static/transfer_curve.png")

DEFAULTS = {
    "idss": "8",
    "vp": "-4",
    "vdd": "15",
    "rd": "2",
    "rs": "1",
}

FIELDS = [
    ("idss", "IDSS", "mA", "เช่น 8"),
    ("vp", "VP (VGS(off))", "V", "เช่น -4 (ต้องเป็นค่าลบ)"),
    ("vdd", "VDD", "V", "เช่น 15"),
    ("rd", "RD", "kΩ", "เช่น 2"),
    ("rs", "RS", "kΩ", "เช่น 1"),
]


def parse_float(name: str, raw: str) -> float:
    if raw is None or raw.strip() == "":
        raise ValueError(f"{name} is required")
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc


def save_transfer_plot(points: list[dict], output_path: Path, qpoint: dict | None = None, rs_kohm: float | None = None) -> None:
    valid_points = [p for p in points if p["id_ma"] is not None]
    vgs = [p["vgs_v"] for p in valid_points]
    ids = [p["id_ma"] for p in valid_points]

    plt.figure(figsize=(7.2, 4.8))
    plt.plot(vgs, ids, marker="o", linewidth=2, color="#1d638b", label="Shockley curve")

    # Self-bias load line: VGS = -ID*RS  =>  ID = -VGS/RS
    if rs_kohm is not None and rs_kohm > 0:
        line_vgs = [vgs[0], 0.0] if vgs else [-4.0, 0.0]
        line_id = [-(v / rs_kohm) for v in line_vgs]
        plt.plot(line_vgs, line_id, "--", color="#0c8078", linewidth=1.8, label=f"Self-bias line: VGS = -ID*RS (RS={rs_kohm:g} kΩ)")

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


def build_transfer_rows(points: list[dict]) -> list[dict]:
    rows = []
    for p in points:
        rows.append({
            "vgs": f"{p['vgs_v']:.2f} V",
            "id": "-" if p["id_ma"] is None else f"{p['id_ma']:.4f} mA",
            "status": p["status"],
        })
    return rows


def build_qpoint_rows(result: dict) -> list[tuple[str, str]]:
    rows = []
    if result.get("idq_ma") is not None:
        rows.append(("IDQ", f"{result['idq_ma']:.6g} mA"))
        rows.append(("VGSQ", f"{result['vgsq_v']:.6g} V"))
        rows.append(("VDS", f"{result['vds_v']:.6g} V"))
    rows.append(("Status", result.get("status", "-")))
    return rows


@app.route("/", methods=["GET"])
def index():
    # show default calculation on first load, allow query-param prefill
    form = DEFAULTS.copy()
    for k in DEFAULTS.keys():
        if k in request.args:
            form[k] = request.args.get(k, "").strip()
    return _render(form)


@app.route("/calculate", methods=["POST"])
def calculate():
    form = {k: request.form.get(k, "").strip() for k in DEFAULTS.keys()}
    return _render(form)


def _render(form: dict[str, str]):
    errors: list[str] = []
    transfer_rows = []
    qpoint_rows = []
    qpoint_message = ""
    plot_url = None

    values = {}
    for key, label, _unit, _ph in FIELDS:
        try:
            values[key] = parse_float(label, form.get(key, ""))
        except ValueError as e:
            errors.append(str(e))

    if not errors:
        try:
            points = transfer_curve(
                idss_ma=values["idss"],
                vp_v=values["vp"],
                vgs_start_v=values["vp"],
                vgs_end_v=0.0,
                step_v=0.5,
            )
            qpoint = solve_self_bias(
                vdd_v=values["vdd"],
                rd_kohm=values["rd"],
                rs_kohm=values["rs"],
                idss_ma=values["idss"],
                vp_v=values["vp"],
            )

            transfer_rows = build_transfer_rows(points)
            save_transfer_plot(points, PLOT_PATH, qpoint=qpoint, rs_kohm=values["rs"])
            plot_url = url_for("static", filename="transfer_curve.png")
            qpoint_rows = build_qpoint_rows(qpoint)
            qpoint_message = qpoint.get("message", "")
            if qpoint.get("status") == "warning":
                # show warning prominently but still show computed values
                pass
        except ValueError as e:
            errors.append(str(e))

    return render_template(
        "index.html",
        fields=FIELDS,
        form=form,
        errors=errors,
        transfer_rows=transfer_rows,
        qpoint_rows=qpoint_rows,
        qpoint_message=qpoint_message,
        qpoint_status=(qpoint_rows[-1][1] if qpoint_rows else ""),
        plot_url=plot_url,
    )


if __name__ == "__main__":
    app.run(debug=True)
