# Copyright (c) 2026 Seif Hashish. MIT License.
"""Plan stills around zero-based cut frames and compare with a fixed tempo."""
import argparse
import sys
from fractions import Fraction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=int, help="total frame count")
    parser.add_argument("cuts", nargs="+", type=int, help="first frames of incoming shots")
    parser.add_argument("--fps", type=Fraction, default=Fraction(60))
    parser.add_argument("--bpm", type=Fraction)
    parser.add_argument("--origin", type=Fraction, default=Fraction(0), help="beat zero in seconds")
    args = parser.parse_args()
    if args.fps <= 0 or (args.bpm is not None and args.bpm <= 0):
        parser.error("fps and bpm must be positive")
    if any(c <= 0 or c >= args.frames for c in args.cuts):
        parser.error("each cut needs an outgoing and an incoming frame")
    if args.origin and args.bpm is None:
        parser.error("origin needs bpm")
    frames = {0, args.frames - 1}
    for cut in sorted(set(args.cuts)):
        frames.update(range(max(0, cut - 2), min(args.frames, cut + 3)))
        if args.bpm:
            t = cut / args.fps - args.origin
            beat = round(t * args.bpm / 60)
            ms = float((t - 60 * beat / args.bpm) * 1000)
            print(f"frame {cut}, beat {beat}, offset {ms:+.2f} ms", file=sys.stderr)
    print(",".join(str(float(i / args.fps)) for i in sorted(frames)))


if __name__ == "__main__":
    main()
