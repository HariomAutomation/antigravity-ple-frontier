#!/usr/bin/env python3
"""Generate publication-quality figures grounded in the 29-task PLE dev evaluation.

Generates into `<repo>/figures/`:
1. fig1_harness_architecture.png — 3-role Planner -> Worker <-> PE Verifier architecture (serve.py @ 2f64c43)
2. fig2_score_cost_pareto.png   — Dev score vs. token compute across 29 tasks + non-dominated frontier
3. fig3_failure_breakdown.png   — Observed outcome distribution across all 29 tasks & 4 disciplines
4. cover_image_ple_frontier.png — Repository / writeup cover banner
"""
from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

OUT_DIR = Path(__file__).resolve().parent.parent / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.style.use(
    "seaborn-v0_8-whitegrid"
    if "seaborn-v0_8-whitegrid" in plt.style.available
    else "default"
)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 10.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.labelweight": "bold",
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "figure.dpi": 300,
})

# Exact verified metrics from the 29-task dev run (gemini/gemini-3.1-flash-lite-preview,
# JUDGE_* unset, harness base 2f64c43, artifacts tree 9df63843..., dataset 9ca4de83...).
# Columns: (id, domain, grading, score, seconds, input_tok, cache_tok, output_tok, empty)
TASKS_29 = [
    ("data-hall-mep-routing", "Mechanical", "checks", 0.000000, 428, 1347989, 1022015, 22944, False),
    ("fire-test-validation-memo", "Mechanical", "rubric", 0.100962, 461, 1516341, 1203338, 10056, False),
    ("data-hall-mep-routing-offset", "Mechanical", "checks", 0.000000, 445, 1494923, 1221515, 22516, False),
    ("eor-review-corrections", "Structural", "checks-judge", 0.000000, 579, 2329484, 1991094, 16582, False),
    ("foundation-strategy", "Civil", "checks-judge", 0.050000, 499, 1536358, 1258365, 12555, False),
    ("landscape-sheet-revision", "Civil", "rubric", 0.025974, 57, 165034, 87341, 3243, False),
    ("data-center-site-model", "Civil", "checks", 0.000000, 247, 598868, 378588, 16176, False),
    ("engineers-estimate-check", "Civil", "rubric", 0.065217, 1293, 4907614, 4260543, 13149, False),
    ("footing-settlement-verification", "Civil", "rubric", 0.161290, 278, 1037381, 717110, 6004, False),
    ("solar-supplemental-review", "Electrical", "rubric", 0.025974, 517, 1958650, 1534347, 5645, False),
    ("solar-witness-test-package", "Electrical", "rubric", 0.149254, 279, 1023401, 749062, 4573, False),
    ("frame-extension-method", "Civil", "checks", 0.138500, 846, 3437499, 2907891, 20537, False),
    ("fire-solve-convergence", "Mechanical", "rubric", 0.031008, 190, 946886, 656563, 4608, False),
    ("les-mesh-resolution", "Mechanical", "rubric", 0.097561, 65, 232588, 123213, 3420, False),
    ("mv-conveyance-study", "Electrical", "checks", 0.011034, 254, 989341, 755376, 15485, False),
    ("data-hall-device-takeoff", "Electrical", "checks", 0.086957, 858, 1675526, 1437420, 9739, False),
    ("division-26-specifications", "Electrical", "checks", 0.000000, 935, 3610334, 2922584, 29019, False),
    ("heat-rejection-life-cycle-cost", "Mechanical", "checks", 0.000000, 838, 2578238, 2252060, 14698, True),
    ("cooling-water-flush-plan", "Mechanical", "checks", 0.050000, 426, 1905026, 1626133, 16552, False),
    ("wind-diaphragm-shear", "Structural", "checks", 0.000000, 296, 907144, 675561, 7461, False),
    ("seismic-diaphragm-shear", "Structural", "checks", 0.084034, 534, 2118910, 1696406, 19729, False),
    ("roof-deck-design", "Structural", "checks", 0.028571, 361, 1276388, 922612, 13840, False),
    ("fill-compaction-acceptance", "Civil", "rubric", 0.101852, 178, 549155, 369820, 4433, False),
    ("shoring-design-verification", "Civil", "rubric", 0.057377, 211, 728041, 498911, 7095, False),
    ("emergency-spillway-check", "Civil", "rubric", 0.000000, 470, 1808169, 1348387, 8852, False),
    ("pre-application-capacity-response", "Electrical", "rubric", 0.102564, 1157, 2884167, 1777211, 7555, False),
    ("permission-to-operate-memo", "Electrical", "rubric", 0.045455, 608, 2180477, 1333932, 5603, False),
    ("backfeed-energization-reply", "Electrical", "rubric", 0.049180, 291, 768310, 325976, 7942, False),
    ("lv-cable-sizing", "Electrical", "checks-judge", 0.000000, 1163, 4879026, 4075728, 26733, False),
]


def generate_fig1_architecture() -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)

    ax.text(
        50, 95,
        "Figure 1: Antigravity PE Frontier Harness Architecture",
        ha="center", va="center", fontsize=13.5, fontweight="bold", color="#1a237e",
    )
    ax.text(
        50, 90.2,
        "serve.py (2f64c43)  |  Stage 2 Model: google-cloud/gemini-4-carbon  |  Dev Evaluation: gemini/gemini-3.1-flash-lite-preview",
        ha="center", va="center", fontsize=8.8, color="#455a64",
    )

    # 1. Evaluator / Relay
    ax.add_patch(patches.FancyBboxPatch(
        (3, 44), 22, 28, boxstyle="round,pad=1.4",
        facecolor="#e8eaf6", edgecolor="#3949ab", linewidth=2,
    ))
    ax.text(14, 66, "Evaluator & Relay", ha="center", va="center", fontweight="bold", color="#1a237e", fontsize=10.5)
    ax.text(
        14, 54.5,
        "taskbridge.py :8765\nModel Proxy / Egress\nRETRY_WAITS (5–120 s)\nshorten() Context Guard",
        ha="center", va="center", fontsize=8.3, color="#283593", linespacing=1.45,
    )

    # 2. Role 1: Read-Only Planner
    ax.add_patch(patches.FancyBboxPatch(
        (35, 67), 28, 17, boxstyle="round,pad=1.4",
        facecolor="#e0f2f1", edgecolor="#00897b", linewidth=2,
    ))
    ax.text(49, 79.5, "Role 1: Read-Only Planner", ha="center", va="center", fontweight="bold", color="#004d40", fontsize=10.2)
    ax.text(
        49, 72.3,
        "PLAN_SHARE = 0.12 (unused time returns to Worker)\nread_file / list_files / bash / mcp_find (read-only)",
        ha="center", va="center", fontsize=8.2, color="#004d40", linespacing=1.35,
    )

    # 3. Role 2: Engineering Worker
    ax.add_patch(patches.FancyBboxPatch(
        (35, 38), 28, 21, boxstyle="round,pad=1.4",
        facecolor="#fff3e0", edgecolor="#fb8c00", linewidth=2,
    ))
    ax.text(49, 53.8, "Role 2: Engineering Worker", ha="center", va="center", fontweight="bold", color="#e65100", fontsize=10.2)
    ax.text(
        49, 44.8,
        "Code-First Python in bash (25k char clip())\nMCPRegistry (mcp_find / mcp_call)\nIFC EXPRESS validation (express_rules=True)",
        ha="center", va="center", fontsize=8.2, color="#bf360c", linespacing=1.35,
    )

    # 4. Role 3: Independent PE Verifier
    ax.add_patch(patches.FancyBboxPatch(
        (35, 9), 28, 20, boxstyle="round,pad=1.4",
        facecolor="#fce4ec", edgecolor="#d81b60", linewidth=2,
    ))
    ax.text(49, 24.3, "Role 3: Independent PE Verifier", ha="center", va="center", fontweight="bold", color="#880e4f", fontsize=10.2)
    ax.text(
        49, 15.8,
        "CHECK_SHARE = 0.25 | MAX_FIX_ROUNDS = 2\ninspect_deliverables() + Scoped Path/Rule Audit\nPASS_ONLY exit gate",
        ha="center", va="center", fontsize=8.2, color="#880e4f", linespacing=1.35,
    )

    # 5. Task Container
    ax.add_patch(patches.FancyBboxPatch(
        (73, 28), 24, 44, boxstyle="round,pad=1.4",
        facecolor="#f3e5f5", edgecolor="#8e24aa", linewidth=2,
    ))
    ax.text(85, 66.5, "Isolated Task Container", ha="center", va="center", fontweight="bold", color="#4a148c", fontsize=10.2)
    ax.text(
        85, 47.5,
        "NO_NETWORK Sandbox\n/filesystem & /app/output\n8–11 Local MCP Apps\n  (Mail, Nextcloud, Wiki.js,\n   MySQL, PDF, Office, Exec)\n29 Dev Tasks (4 Domains)\nVerified Artifact Export",
        ha="center", va="center", fontsize=8.2, color="#4a148c", linespacing=1.45,
    )

    arrow_kw = dict(arrowstyle="->", lw=2, color="#37474f")
    ax.annotate("", xy=(35, 75), xytext=(25, 62), arrowprops=arrow_kw)
    ax.annotate("", xy=(49, 59), xytext=(49, 67), arrowprops=arrow_kw)
    ax.annotate("", xy=(49, 29), xytext=(49, 38), arrowprops=arrow_kw)
    ax.annotate(
        "", xy=(35, 48), xytext=(35, 19),
        arrowprops=dict(arrowstyle="->", lw=2, color="#d81b60", connectionstyle="arc3,rad=0.32"),
    )
    ax.text(27.2, 33.5, "Fix Loop\n(<= 2 rounds)", color="#d81b60", fontsize=8.2, fontweight="bold", ha="center")

    ax.annotate("", xy=(73, 58), xytext=(63, 73), arrowprops=arrow_kw)
    ax.annotate("", xy=(73, 49), xytext=(63, 49), arrowprops=arrow_kw)
    ax.annotate("", xy=(73, 38), xytext=(63, 19), arrowprops=arrow_kw)

    out_path = OUT_DIR / "fig1_harness_architecture.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated {out_path}")


def generate_fig2_score_cost() -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.2, 5.4), dpi=300,
        gridspec_kw={"width_ratios": [2.2, 1.15]},
    )

    domain_cfg = {
        "Civil": ("#1976d2", "o"),
        "Electrical": ("#2e7d32", "s"),
        "Mechanical": ("#f57c00", "^"),
        "Structural": ("#8e24aa", "D"),
    }

    # Left: Score vs Total Compute Tokens (input + output in Millions) across all 29 tasks
    for dom, (color, marker) in domain_cfg.items():
        pts = [t for t in TASKS_29 if t[1] == dom]
        xs = [(t[5] + t[7]) / 1e6 for t in pts]
        ys = [t[3] for t in pts]
        ax1.scatter(
            xs, ys, s=75, color=color, marker=marker, alpha=0.88,
            edgecolors="#212121", linewidths=0.8, label=f"{dom} (n={len(pts)})", zorder=4,
        )

    # Mark empty artifact task
    empty_t = [t for t in TASKS_29 if t[8]]
    for t in empty_t:
        ax1.scatter(
            [(t[5] + t[7]) / 1e6], [t[3]], s=90, facecolors="none",
            edgecolors="#c62828", linewidths=1.6, zorder=5, label="Empty Artifact (n=1)",
        )

    # Non-dominated Pareto frontier (highest score at <= token budget)
    ordered = sorted(TASKS_29, key=lambda t: (t[5] + t[7]) / 1e6)
    frontier_x, frontier_y = [], []
    best = -1.0
    for t in ordered:
        sc = t[3]
        if sc > best:
            best = sc
            frontier_x.append((t[5] + t[7]) / 1e6)
            frontier_y.append(sc)
    ax1.step(
        frontier_x, frontier_y, where="post", linestyle="--", color="#37474f",
        lw=1.7, alpha=0.85, zorder=3, label="Efficiency Frontier (29 tasks)",
    )

    mean_score = sum(t[3] for t in TASKS_29) / len(TASKS_29)
    ax1.axhline(
        mean_score, color="#d32f2f", linestyle=":", lw=1.6, zorder=2,
        label=f"Mean Score = {mean_score:.4f}",
    )

    # Clean non-overlapping callouts for standout tasks
    annotations = [
        ("footing-settlement-verification", "footing-settlement\n(0.161, 1.04M)", (1.42, 0.165), "left"),
        ("solar-witness-test-package", "solar-witness-test\n(0.149, 1.03M)", (1.42, 0.141), "left"),
        ("frame-extension-method", "frame-extension\n(0.139, 3.46M)", (2.92, 0.148), "right"),
        ("les-mesh-resolution", "les-mesh\n(0.098, 0.24M)", (0.18, 0.123), "left"),
        ("pre-application-capacity-response", "pre-app-capacity\n(0.103, 2.89M)", (2.89, 0.118), "center"),
        ("heat-rejection-life-cycle-cost", "heat-rejection\n(empty refusal)", (2.59, 0.017), "center"),
    ]
    by_id = {t[0]: t for t in TASKS_29}
    for tid, label, (tx, ty), ha in annotations:
        t = by_id[tid]
        x, y = (t[5] + t[7]) / 1e6, t[3]
        ax1.annotate(
            label, xy=(x, y), xytext=(tx, ty), ha=ha, va="center",
            fontsize=7.8, fontweight="bold", color="#263238",
            arrowprops=dict(arrowstyle="->", color="#78909c", lw=0.9),
            bbox=dict(boxstyle="round,pad=0.18", facecolor="#ffffff", edgecolor="#cfd8dc", alpha=0.88),
            zorder=6,
        )

    ax1.set_title("A. Task Score vs. Compute Tokens (29 Dev Tasks)", pad=10)
    ax1.set_xlabel("Total Tokens per Task (Millions: input + output)")
    ax1.set_ylabel("Measured Dev-Set Score")
    ax1.set_xlim(-0.15, 5.25)
    ax1.set_ylim(-0.012, 0.185)
    ax1.legend(loc="upper right", frameon=True, fontsize=7.9, facecolor="#ffffff", framealpha=0.95, markerscale=0.82, labelspacing=0.4)

    # Right: Domain & Grading Mode Mean Scores
    categories = [
        ("Civil (n=9)", 0.066690, "#1976d2"),
        ("Electrical (n=9)", 0.052269, "#2e7d32"),
        ("Mechanical (n=7)", 0.039933, "#f57c00"),
        ("Structural (n=4)", 0.028151, "#8e24aa"),
        ("rubric (n=14)", 0.072405, "#00897b"),
        ("checks (n=12)", 0.033258, "#5c6bc0"),
        ("checks-judge (n=3)", 0.016667, "#78909c"),
    ]
    y_pos = np.arange(len(categories))[::-1]
    vals = [c[1] for c in categories]
    cols = [c[2] for c in categories]
    labels = [c[0] for c in categories]

    ax2.barh(y_pos, vals, height=0.62, color=cols, alpha=0.9, edgecolor="#212121", linewidth=0.6)
    ax2.axvline(mean_score, color="#d32f2f", linestyle=":", lw=1.5, label=f"Mean ({mean_score:.3f})")
    ax2.axhline(2.5, color="#b0bec5", linestyle="-", lw=1.0)
    for y, v in zip(y_pos, vals):
        ax2.text(v + 0.002, y, f"{v:.4f}", va="center", ha="left", fontsize=8.3, fontweight="bold", color="#263238")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.8, fontweight="bold")
    ax2.set_xlim(0, 0.095)
    ax2.set_xlabel("Mean Dev-Set Score")
    ax2.set_title("B. Mean by Domain & Grading", pad=10)
    ax2.legend(loc="lower right", fontsize=8.0, frameon=True)

    fig.suptitle(
        "Figure 2: Dev-Set Efficiency & Score Distribution (gemini/gemini-3.1-flash-lite-preview | Total 51.75M Tokens, 4.10 h)",
        fontsize=11.5, fontweight="bold", y=1.01, color="#1a237e",
    )

    out_path = OUT_DIR / "fig2_score_cost_pareto.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated {out_path}")


def generate_fig3_failure_breakdown() -> None:
    fig, ax = plt.subplots(figsize=(9.6, 5.2), dpi=300)

    groups = [
        ("Civil", [t for t in TASKS_29 if t[1] == "Civil"]),
        ("Electrical", [t for t in TASKS_29 if t[1] == "Electrical"]),
        ("Mechanical", [t for t in TASKS_29 if t[1] == "Mechanical"]),
        ("Structural", [t for t in TASKS_29 if t[1] == "Structural"]),
        ("Overall", TASKS_29),
    ]

    high = np.array([sum(1 for t in g if t[3] >= 0.10) for _, g in groups])
    mid = np.array([sum(1 for t in g if 0.0 < t[3] < 0.10) for _, g in groups])
    zero_usable = np.array([sum(1 for t in g if t[3] == 0.0 and not t[8]) for _, g in groups])
    zero_empty = np.array([sum(1 for t in g if t[8]) for _, g in groups])

    x = np.arange(len(groups))
    width = 0.54

    ax.bar(x, high, width, label="Score >= 0.10 (6 tasks)", color="#2e7d32")
    ax.bar(x, mid, width, bottom=high, label="0.00 < Score < 0.10 (14 tasks)", color="#66bb6a")
    ax.bar(
        x, zero_usable, width, bottom=high + mid,
        label="Score = 0.000, Usable Artifact (8 tasks)", color="#ffa726",
    )
    ax.bar(
        x, zero_empty, width, bottom=high + mid + zero_usable,
        label="Score = 0.000, Empty Refusal (1 task)", color="#ef5350",
    )

    xlabels = []
    for name, g in groups:
        mean_s = sum(t[3] for t in g) / len(g)
        xlabels.append(f"{name}\n(n={len(g)}, mean={mean_s:.3f})")

    totals = high + mid + zero_usable + zero_empty
    for i, total in enumerate(totals):
        ax.text(i, total + 0.5, f"n={total}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#263238")
        # Show non-zero segment counts cleanly inside bars when >= 2
        cum = 0
        for arr in (high, mid, zero_usable, zero_empty):
            v = int(arr[i])
            if v >= 1:
                ax.text(i, cum + v / 2.0, str(v), ha="center", va="center", fontsize=8.5, fontweight="bold", color="#ffffff")
            cum += v

    ax.set_title("Figure 3: Verified Outcome Breakdown Across All 29 Dev Tasks", pad=12)
    ax.set_ylabel("Number of Dev Tasks")
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels, fontweight="bold")
    ax.set_ylim(0, 33)
    ax.legend(loc="upper left", frameon=True, fontsize=9.0, facecolor="#ffffff", framealpha=0.95)

    out_path = OUT_DIR / "fig3_failure_breakdown.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated {out_path}")


def generate_cover_image() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.3))
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)

    ax.add_patch(patches.Rectangle((0, 0), 100, 100, facecolor="#0d1b2a"))
    ax.add_patch(patches.Rectangle((0, 94), 100, 6, facecolor="#1976d2"))

    ax.text(
        50, 79, "ANTIGRAVITY PE FRONTIER",
        ha="center", va="center", fontsize=26, fontweight="bold", color="#ffffff",
    )
    ax.text(
        50, 68.5, "Three-Role Engineering Agent Harness for Physical-Engineering's Last Exam",
        ha="center", va="center", fontsize=13, color="#90caf9",
    )

    badges = [
        ("Architecture", "Planner -> Worker\n<-> PE Verifier\n(MAX_FIX_ROUNDS=2)", "#0288d1"),
        ("Stage 2 Model", "google-cloud/\ngemini-4-carbon\n(REASONING: high)", "#7b1fa2"),
        ("29-Task Dev Run", "29/29 Completed\n28/29 Usable Artifacts\nMean Score: 0.050", "#388e3c"),
        ("Engineering Scope", "Civil · Electrical\nMechanical · Structural\n(8-11 MCP Servers)", "#e65100"),
    ]
    for i, (title, val, col) in enumerate(badges):
        bx = 4.0 + i * 23.8
        ax.add_patch(patches.FancyBboxPatch(
            (bx, 27), 19.6, 29, boxstyle="round,pad=0.7",
            facecolor="#1b263b", edgecolor=col, linewidth=2,
        ))
        ax.text(bx + 9.8, 50.5, title, ha="center", va="center", fontsize=10.2, fontweight="bold", color="#e0e1dd")
        ax.text(bx + 9.8, 37.5, val, ha="center", va="center", fontsize=8.8, color="#b0c4de", linespacing=1.4)

    ax.text(
        50, 12,
        "Physical-Engineering's Last Exam (PLE-Bench)  |  Verified 29/29 Dev Artifacts  |  Team Antigravity",
        ha="center", va="center", fontsize=10.5, color="#778da9",
    )

    out_path = OUT_DIR / "cover_image_ple_frontier.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated {out_path}")


if __name__ == "__main__":
    generate_fig1_architecture()
    generate_fig2_score_cost()
    generate_fig3_failure_breakdown()
    generate_cover_image()
