#!/usr/bin/env python3
"""Stream the GY-63 / MS5611 readings from the STM32 over the ST-LINK SWD link.

Starts OpenOCD (SWD, 1 MHz), connects to its telnet server and polls the
diagnostic RAM slots that the bring-up firmware updates every second.
"""
import re
import socket
import subprocess
import sys
import time
from datetime import datetime

SYMBOLS = {
    "g_ms_errors": 0x20000020,
    "g_ms_reads": 0x20000024,
    "g_ms_temp_c_x100": 0x20000028,
    "g_ms_press_pa": 0x2000002C,
    "g_ms_status": 0x20000030,
    "g_ms_chip": 0x20000068,
}
CHIP_NAMES = {0: "?", 1: "MS5611", 2: "MS5607"}


def start_openocd():
    proc = subprocess.Popen(
        ["openocd",
         "-f", "interface/stlink.cfg", "-c", "transport select hla_swd",
         "-f", "target/stm32f4x.cfg", "-c", "adapter speed 1000", "-c", "init"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:
            sock = socket.create_connection(("127.0.0.1", 4444), timeout=0.5)
        except OSError:
            time.sleep(0.1)
            continue
        sock.settimeout(0.3)
        try:
            sock.recv(4096)  # banner / telnet negotiation (best effort)
        except OSError:
            pass
        return proc, sock
    proc.terminate()
    raise SystemExit("openocd telnet port 4444 did not come up")


def mdw(sock, addr, count=1):
    sock.sendall(f"mdw 0x{addr:08x} {count}\n".encode())
    buf = b""
    deadline = time.time() + 2.0
    while time.time() < deadline:
        try:
            data = sock.recv(4096)
        except socket.timeout:
            continue
        if not data:
            break
        buf += data
        m = re.search(rb"0x[0-9a-fA-F]+: ?((?:[0-9a-fA-F]{8} ?)+)", buf)
        if m:
            return [int(x, 16) for x in m.group(1).split()]
    return None


def signed32(v):
    return v - (1 << 32) if v & 0x80000000 else v


def main():
    once = "--once" in sys.argv
    proc, sock = start_openocd()
    print("\033[2J\033[H", end="")
    print("EE304 bench — GY-63 / MS5611 stream over ST-LINK SWD (1 Hz)")
    print("Ctrl-C to stop\n")
    print(f"{'time':8}  {'pressure hPa':>12}  {'Pa':>7}  {'temp °C':>8}  {'chip':>6}  {'reads':>5}  {'errs':>4}")
    print("-" * 70)
    last_reads = None
    try:
        while True:
            a = mdw(sock, SYMBOLS["g_ms_errors"], 1) or [0]
            b = mdw(sock, SYMBOLS["g_ms_reads"], 4) or [0, 0, 0, 0]
            c = mdw(sock, SYMBOLS["g_ms_chip"], 1) or [0]
            errs = a[0]
            reads = b[0]
            temp = signed32(b[1]) / 100.0
            press = signed32(b[2])
            chip = CHIP_NAMES.get(c[0], "?")
            now = datetime.now().strftime("%H:%M:%S")
            print(f"{now:8}  {press / 100.0:12.2f}  {press:7d}  {temp:8.2f}  {chip:>6}  {reads:5d}  {errs:4d}")
            last_reads = reads
            if once:
                break
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            sock.close()
        except OSError:
            pass
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    main()
