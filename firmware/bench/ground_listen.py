#!/usr/bin/env python3
"""Listen on the ground E15-USB-T2 (CH340) serial port and log the payload stream.

Usage: python3 firmware/bench/ground_listen.py [/dev/ttyUSB0] [logfile]

Reads 9600 8N1, prints each line with a local timestamp and appends
`<epoch> <line>` to the log file (default ~/ee304_field_<time>.log).
Ctrl+C prints summary: lines, bytes, mean interval, max gap.
"""
import os
import sys
import termios
import time
import tty

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"
LOG = sys.argv[2] if len(sys.argv) > 2 else time.strftime("~/ee304_field_%Y%m%d_%H%M%S.log")
LOG = os.path.expanduser(LOG)


def main():
    fd = os.open(PORT, os.O_RDONLY | os.O_NOCTTY)
    tty.setraw(fd)
    attr = termios.tcgetattr(fd)
    attr[4] = attr[5] = termios.B9600
    termios.tcsetattr(fd, termios.TCSANOW, attr)

    log = open(LOG, "a", buffering=1)
    buf = b""
    lines = 0
    nbytes = 0
    stamps = []
    t0 = time.time()
    print("listening %s @9600 -> %s" % (PORT, LOG), flush=True)
    try:
        while True:
            chunk = os.read(fd, 256)
            if not chunk:
                continue
            nbytes += len(chunk)
            buf += chunk
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                text = raw.replace(b"\r", b"").decode("ascii", "replace")
                now = time.time()
                lines += 1
                stamps.append(now)
                log.write("%.3f %s\n" % (now, text))
                print("[%7.1fs] %s" % (now - t0, text), flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        os.close(fd)
        log.close()
        if len(stamps) >= 2:
            gaps = [b - a for a, b in zip(stamps, stamps[1:])]
            print("\nlines=%d bytes=%d  mean gap %.3fs  max gap %.3fs" %
                  (lines, nbytes, sum(gaps) / len(gaps), max(gaps)))
        else:
            print("\nlines=%d bytes=%d" % (lines, nbytes))


if __name__ == "__main__":
    main()
