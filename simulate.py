"""Compare representative cellular generations using a simplified link model."""

import argparse
import csv
import math
import random
import sys
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Profile:
    generation: str
    technology: str
    bandwidth_hz: int
    bits_per_symbol: int
    payload_fraction: float
    fixed_delay_ms: float


PROFILES = (
    Profile("1G", "Analog voice", 30_000, 0, 0, 0),
    Profile("2G", "GSM/GPRS", 200_000, 1, 0.285, 250),
    Profile("3G", "UMTS/HSPA", 5_000_000, 2, 0.7, 100),
    Profile("4G", "LTE", 20_000_000, 4, 0.75, 25),
    Profile("5G", "NR", 100_000_000, 6, 0.8, 8),
    Profile("6G", "IMT-2030 scenario", 400_000_000, 8, 0.8, 2),
)


@dataclass(frozen=True)
class Result:
    generation: str
    technology: str
    modeled_ber: Optional[float]
    sampled_ber: Optional[float]
    payload_mbps: Optional[float]
    goodput_mbps: Optional[float]
    one_way_ms: Optional[float]


def simulate(profile, ebn0_db, packet_bytes, distance_km, trials, rng):
    if profile.bits_per_symbol == 0:
        return Result(profile.generation, profile.technology, None, None, None, None, None)

    bits = profile.bits_per_symbol
    ebn0 = 10 ** (ebn0_db / 10)
    if bits <= 2:
        ber = 0.5 * math.erfc(math.sqrt(ebn0))
    else:
        constellation = 2 ** bits
        ber = (2 / bits) * (1 - 1 / math.sqrt(constellation)) * math.erfc(
            math.sqrt(3 * bits * ebn0 / (2 * (constellation - 1)))
        )

    sampled_ber = sum(rng.random() < ber for _ in range(trials)) / trials
    packet_bits = 8 * packet_bytes
    payload_bps = profile.bandwidth_hz * bits * profile.payload_fraction
    packet_success = math.exp(packet_bits * math.log1p(-ber))
    propagation_ms = distance_km * 1000 / 299_792_458 * 1000
    latency = profile.fixed_delay_ms + 1000 * packet_bits / payload_bps + propagation_ms
    return Result(profile.generation, profile.technology, ber, sampled_ber,
                  payload_bps / 1e6, payload_bps * packet_success / 1e6, latency)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generation", choices=[p.generation for p in PROFILES],
                        help="simulate one generation (default: all)")
    parser.add_argument("--ebn0-db", type=float, default=15, help="energy per bit / noise density in dB")
    parser.add_argument("--packet-bytes", type=int, default=128)
    parser.add_argument("--distance-km", type=float, default=5, help="one-way radio path length")
    parser.add_argument("--trials", type=int, default=100_000, help="sampled bits per digital profile")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--csv", action="store_true", help="write CSV to standard output")
    args = parser.parse_args()
    if not -30 <= args.ebn0_db <= 60:
        parser.error("--ebn0-db must be between -30 and 60")
    if not 0 <= args.distance_km <= 100_000:
        parser.error("--distance-km must be between 0 and 100000")
    if not 1 <= args.packet_bytes <= 65_535:
        parser.error("--packet-bytes must be between 1 and 65535")
    if not 1 <= args.trials <= 10_000_000:
        parser.error("--trials must be between 1 and 10000000")

    rows = [tuple(Result.__dataclass_fields__)]
    for index, profile in enumerate(PROFILES):
        if args.generation and args.generation != profile.generation:
            continue
        result = simulate(profile, args.ebn0_db, args.packet_bytes, args.distance_km,
                          args.trials, random.Random(args.seed + index))
        rows.append(tuple("N/A" if value is None else format(value, ".6g")
                          if isinstance(value, float) else value
                          for value in vars(result).values()))

    if args.csv:
        csv.writer(sys.stdout).writerows(rows)
    else:
        widths = [max(map(len, column)) for column in zip(*rows)]
        for row in rows:
            print("  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())


if __name__ == "__main__":
    main()
