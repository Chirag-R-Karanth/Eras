"""Render an animated comparison of cellular link metrics to a GIF."""

import argparse
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.ticker import FixedLocator, FuncFormatter

from simulate import PROFILES, simulate


BACKGROUND = "#101827"
PANEL = "#172337"
TEXT = "#edf4ff"
MUTED = "#b8c9df"
COLORS = ("#ffb977", "#ffe17c", "#67e2b0", "#74caff", "#c6abff")
RATE_FLOOR = 1e-6
BER_FLOOR = 1e-12


def style_axis(axis, title, xlabel):
    axis.set_facecolor(PANEL)
    axis.set_title(title, color=TEXT, loc="left", fontweight="bold", pad=12)
    axis.set_xlabel(xlabel, color=MUTED)
    axis.tick_params(colors=MUTED, labelsize=9, length=0)
    axis.set_axisbelow(True)
    axis.grid(axis="x", color="#34445b", linewidth=0.7)
    for spine in axis.spines.values():
        spine.set_visible(False)


def render(path, frames, fps, packet_bytes, max_distance):
    profiles = PROFILES[1:]
    rng = random.Random(0)
    sweep = [2 + 28 * frame / (frames - 1) for frame in range(frames)]
    distances = [max_distance * frame / (frames - 1) for frame in range(frames)]
    scenarios = [
        [simulate(profile, ebn0, packet_bytes, distance, 1, rng) for profile in profiles]
        for ebn0, distance in zip(sweep, distances)
    ]

    fig = plt.figure(figsize=(12, 7.2), facecolor=BACKGROUND)
    fig.text(0.065, 0.926, "Cellular networks through the generations",
             color=TEXT, fontsize=25, fontweight="bold")
    status = fig.text(0.066, 0.871, "", color=MUTED, fontsize=12)
    fig.text(0.066, 0.035, "1G is analog voice  •  6G is hypothetical  •  Rates and delays are modeled",
             color=MUTED, fontsize=10)
    grid = fig.add_gridspec(2, 2, left=0.08, right=0.95, top=0.80, bottom=0.15,
                            wspace=0.28, hspace=0.55, width_ratios=(1.25, 1))
    ber = fig.add_subplot(grid[:, 0])
    rate = fig.add_subplot(grid[0, 1])
    delay = fig.add_subplot(grid[1, 1])

    style_axis(ber, "Bit error rate", "Energy per bit / noise density (dB)")
    ber.set(xlim=(2, 30), ylim=(BER_FLOOR, 1), yscale="log")
    ber.yaxis.set_major_locator(FixedLocator([1e-12, 1e-9, 1e-6, 1e-3, 1]))
    ber.grid(axis="y", color="#34445b", linewidth=0.7)
    cursor = ber.axvline(sweep[0], color=TEXT, alpha=0.5, linestyle="--")
    points = []
    for index, (profile, color) in enumerate(zip(profiles, COLORS)):
        values = [max(results[index].modeled_ber, BER_FLOOR) for results in scenarios]
        linestyle = "--" if profile.generation == "3G" else "-"
        ber.plot(sweep, values, color=color, linewidth=2, linestyle=linestyle,
                 label=profile.generation)
        point, = ber.plot([], [], "o", color=color, markeredgecolor=BACKGROUND, zorder=4)
        points.append(point)
    ber.legend(loc="upper right", ncol=3, facecolor=PANEL, edgecolor="#34445b",
               labelcolor=TEXT, fontsize=9)
    ber.text(0.03, 0.04, "2G and 3G share a BER curve\nValues below 10⁻¹² shown at the floor",
             transform=ber.transAxes, color=MUTED, fontsize=9,
             bbox={"facecolor": PANEL, "edgecolor": "none", "alpha": 0.9})

    style_axis(rate, "Packet goodput", "Mbps (log scale)")
    style_axis(delay, "One-way packet latency", "Milliseconds (log scale)")
    for axis in (rate, delay):
        axis.set_xscale("log")
        axis.set_yticks(range(len(profiles)), [profile.generation for profile in profiles])
        axis.set_ylim(len(profiles) - 0.5, -0.5)
        axis.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.3g}"))

    rate.set_xlim(RATE_FLOOR, 5000)
    rate.xaxis.set_major_locator(FixedLocator([1e-6, 1e-3, 1, 1000]))
    delay.set_xlim(1, max(result.one_way_ms for result in scenarios[-1]) * 2)
    delay.xaxis.set_major_locator(FixedLocator([1, 10, 100]))

    rate.barh(range(len(profiles)),
              [result.payload_mbps - RATE_FLOOR for result in scenarios[0]],
              left=RATE_FLOOR, color="#34445b", height=0.56)
    rate_bars = rate.barh(range(len(profiles)), [0] * len(profiles),
                         left=RATE_FLOOR, color=COLORS, height=0.56)
    delay_bars = delay.barh(range(len(profiles)), [0] * len(profiles),
                           left=1, color=COLORS, height=0.56)
    rate_text = [rate.text(0.98, index, "", transform=rate.get_yaxis_transform(),
                           ha="right", va="center", color=TEXT, fontsize=9,
                           bbox={"facecolor": PANEL, "edgecolor": "none", "pad": 1})
                 for index in range(len(profiles))]
    delay_text = [delay.text(0.98, index, "", transform=delay.get_yaxis_transform(),
                             ha="right", va="center", color=TEXT, fontsize=9,
                             bbox={"facecolor": PANEL, "edgecolor": "none", "pad": 1})
                  for index in range(len(profiles))]

    def update(frame):
        ebn0 = sweep[frame]
        status.set_text(f"Eb/N₀  {ebn0:4.1f} dB     |     Radio path  {distances[frame]:5.1f} km"
                        f"     |     Packet  {packet_bytes:,} bytes")
        cursor.set_xdata([ebn0, ebn0])
        for index, result in enumerate(scenarios[frame]):
            points[index].set_data([ebn0], [max(result.modeled_ber, BER_FLOOR)])
            rate_bars[index].set_width(max(0, result.goodput_mbps - RATE_FLOOR))
            delay_bars[index].set_width(result.one_way_ms - 1)
            rate_text[index].set_text(f"{result.goodput_mbps:.3g}" if
                                      result.goodput_mbps >= RATE_FLOOR else "< 1e−6")
            delay_text[index].set_text(f"{result.one_way_ms:.2f}")

    # Hold each endpoint before changing direction to make the GIF loop smoothly.
    timeline = ([0] * fps + list(range(1, frames)) + [frames - 1] * fps
                + list(range(frames - 2, 0, -1)))
    animation = FuncAnimation(fig, update, frames=timeline)
    try:
        animation.save(path, writer=PillowWriter(fps=fps), dpi=90)
    finally:
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("cellular-metrics.gif"))
    parser.add_argument("--frames", type=int, default=41, help="frames in each sweep")
    parser.add_argument("--fps", type=int, default=10)
    parser.add_argument("--packet-bytes", type=int, default=128)
    parser.add_argument("--max-distance-km", type=float, default=100)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".gif":
        parser.error("--output must end in .gif")
    if not 2 <= args.frames <= 120 or not 1 <= args.fps <= 30:
        parser.error("use 2–120 frames and 1–30 fps")
    if not 1 <= args.packet_bytes <= 65_535:
        parser.error("--packet-bytes must be between 1 and 65535")
    if not 0 <= args.max_distance_km <= 100_000:
        parser.error("--max-distance-km must be between 0 and 100000")
    render(args.output, args.frames, args.fps, args.packet_bytes, args.max_distance_km)


if __name__ == "__main__":
    main()
