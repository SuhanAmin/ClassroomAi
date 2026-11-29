"""
Fix ONLY the Context Flow Diagram in Chapter_4_System_Design.docx.
- Clean black-and-white diagram, no overlapping text/lines.
- Arrows touch entity/process borders exactly.
- Replaces media/image2.png inside the existing docx.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import math, io, os

SRC_DOCX = r"d:\lecture_Ai\Chapter_4_System_Design.docx"
OUT_DOCX = r"d:\lecture_Ai\Chapter_4_System_Design_Fixed.docx"


def circle_border(cx, cy, r, tx, ty):
    """Point on circle border toward (tx, ty)."""
    angle = math.atan2(ty - cy, tx - cx)
    return cx + r * math.cos(angle), cy + r * math.sin(angle)


def draw_context_flow_diagram() -> bytes:
    fig, ax = plt.subplots(figsize=(15, 10))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Title
    ax.text(7.5, 9.4, "ClassroomAI \u2014 Context Flow Diagram (Level 0 DFD)",
            ha="center", va="center", fontsize=15, fontweight="bold",
            fontfamily="serif", color="black")

    # ── Central process circle ──
    cx, cy, cr = 7.5, 4.8, 1.5
    circle = plt.Circle((cx, cy), cr, fill=False, linewidth=2.5,
                         edgecolor="black")
    ax.add_patch(circle)
    ax.text(cx, cy + 0.50, "0.0", ha="center", va="center",
            fontsize=13, fontweight="bold", color="black")
    ax.text(cx, cy + 0.05, "ClassroomAI", ha="center", va="center",
            fontsize=11, fontweight="bold", color="black")
    ax.text(cx, cy - 0.35, "Lecture Intelligence", ha="center", va="center",
            fontsize=9, color="black")
    ax.text(cx, cy - 0.65, "Platform", ha="center", va="center",
            fontsize=9, color="black")

    # ── External entities ──
    # Lecturer (left) - entity box from x=0.5 to x=3.1, y centred at 4.8
    l_left, l_right = 0.5, 3.1
    l_top, l_bot = 5.65, 3.95
    l_cx, l_cy = (l_left + l_right) / 2, (l_top + l_bot) / 2
    # Double border
    ax.add_patch(Rectangle((l_left - 0.08, l_bot - 0.08),
                            (l_right - l_left) + 0.16, (l_top - l_bot) + 0.16,
                            linewidth=2.0, edgecolor="black", facecolor="white"))
    ax.add_patch(Rectangle((l_left, l_bot),
                            l_right - l_left, l_top - l_bot,
                            linewidth=1.5, edgecolor="black", facecolor="white"))
    ax.text(l_cx, l_cy + 0.12, "Lecturer", ha="center", va="center",
            fontsize=12, fontweight="bold", color="black")
    ax.text(l_cx, l_cy - 0.25, "(Instructor)", ha="center", va="center",
            fontsize=11, fontweight="bold", color="black")

    # Student (right) - entity box
    s_left, s_right = 11.9, 14.5
    s_top, s_bot = 5.65, 3.95
    s_cx, s_cy = (s_left + s_right) / 2, (s_top + s_bot) / 2
    ax.add_patch(Rectangle((s_left - 0.08, s_bot - 0.08),
                            (s_right - s_left) + 0.16, (s_top - s_bot) + 0.16,
                            linewidth=2.0, edgecolor="black", facecolor="white"))
    ax.add_patch(Rectangle((s_left, s_bot),
                            s_right - s_left, s_top - s_bot,
                            linewidth=1.5, edgecolor="black", facecolor="white"))
    ax.text(s_cx, s_cy + 0.12, "Student", ha="center", va="center",
            fontsize=12, fontweight="bold", color="black")
    ax.text(s_cx, s_cy - 0.25, "(Learner)", ha="center", va="center",
            fontsize=11, fontweight="bold", color="black")

    # ── Arrow helper ──
    akw = dict(arrowstyle="-|>", mutation_scale=16, lw=1.5, color="black")

    def h_arrow(x1, y, x2, label):
        """Horizontal arrow from x1 to x2 at height y, label above."""
        ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=akw)
        mid = (x1 + x2) / 2
        ax.text(mid, y + 0.25, label, ha="center", va="bottom",
                fontsize=8.2, fontstyle="italic", color="black")

    # ── Compute exact border contact points ──
    # Left entity right edge = l_right
    # Right entity left edge = s_left
    # Circle border points (for horizontal arrows at various y)

    # === LECTURER → SYSTEM (3 input flows, top portion) ===
    y1, y2, y3 = 7.6, 6.7, 5.8  # well-spaced y positions
    cb1 = circle_border(cx, cy, cr, l_right, y1)[0]
    cb2 = circle_border(cx, cy, cr, l_right, y2)[0]
    cb3 = circle_border(cx, cy, cr, l_right, y3)[0]

    h_arrow(l_right, y1, cb1, "1. Audio (Offline) / Live Video (Online)")
    h_arrow(l_right, y2, cb2, "2. Course Slides, Syllabi & Voice Sample")
    h_arrow(l_right, y3, cb3, "3. Class Setup & Access Rules")

    # === SYSTEM → LECTURER (2 output flows, bottom portion) ===
    y4, y5 = 3.5, 2.6
    cb4 = circle_border(cx, cy, cr, l_right, y4)[0]
    cb5 = circle_border(cx, cy, cr, l_right, y5)[0]

    h_arrow(cb4, y4, l_right, "4. Real-time Transcripts, Notes & Analytics")
    h_arrow(cb5, y5, l_right, "5. Classroom Reports")

    # === STUDENT → SYSTEM (2 input flows, top portion) ===
    y6, y7 = 7.2, 6.3
    cb6 = circle_border(cx, cy, cr, s_left, y6)[0]
    cb7 = circle_border(cx, cy, cr, s_left, y7)[0]

    h_arrow(s_left, y6, cb6, "1. Class Join Code & Search Queries")
    h_arrow(s_left, y7, cb7, "2. Voice/Text Chat Questions & Quiz Inputs")

    # === SYSTEM → STUDENT (2 output flows, bottom portion) ===
    y8, y9 = 3.5, 2.6
    cb8 = circle_border(cx, cy, cr, s_left, y8)[0]
    cb9 = circle_border(cx, cy, cr, s_left, y9)[0]

    h_arrow(cb8, y8, s_left, "3. Multi-modal Notes, Summaries & Quizzes")
    h_arrow(cb9, y9, s_left, "4. Cloned Lecturer Voice Audio & Answers")

    # ── Save ──
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def replace_image_in_docx(docx_path, out_path, rid, new_png_bytes):
    from docx import Document as DocxDocument
    doc = DocxDocument(docx_path)
    image_part = doc.part.rels[rid].target_part
    image_part._blob = new_png_bytes
    doc.save(out_path)
    return out_path


if __name__ == "__main__":
    print("Generating clean Context Flow Diagram (B&W)...")
    png_data = draw_context_flow_diagram()

    standalone = os.path.join(os.path.dirname(SRC_DOCX), "context_flow_diagram_fixed.png")
    with open(standalone, "wb") as f:
        f.write(png_data)
    print(f"  Standalone PNG saved: {standalone}")

    print("Replacing image in Chapter_4_System_Design.docx ...")
    replace_image_in_docx(SRC_DOCX, OUT_DOCX, "rId11", png_data)
    print(f"  Done -> {OUT_DOCX}")
