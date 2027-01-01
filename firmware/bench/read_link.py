#!/usr/bin/env python3
"""Read the E22 air-link bench slots over SWD (board runs build/e22_link.bin)."""
import os
import re
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ELF = os.path.join(HERE, "..", "build", "e22_link.elf")


def load_symbols(elf):
    out = subprocess.run(["arm-none-eabi-nm", elf], capture_output=True, text=True).stdout
    syms = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) == 3 and p[1] in ("B", "b", "D", "d"):
            syms[p[2]] = int(p[0], 16)
    return syms


def start_openocd():
    proc = subprocess.Popen(
        ["openocd", "-f", "interface/stlink.cfg", "-c", "transport select hla_swd",
         "-f", "target/stm32f4x.cfg", "-c", "adapter speed 1000", "-c", "init"],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    for _ in range(80):
        if proc.poll() is not None:
            err = (proc.stderr.read() or "").strip().splitlines()
            raise SystemExit("openocd exited: %s" % (" / ".join(err[-3:]) if err else "no ST-LINK?"))
        try:
            sock = socket.create_connection(("127.0.0.1", 4444), timeout=0.5)
        except OSError:
            time.sleep(0.1)
            continue
        sock.settimeout(0.3)
        try:
            sock.recv(4096)
        except OSError:
            pass
        return proc, sock
    proc.terminate()
    raise SystemExit("openocd telnet port 4444 did not come up")


def mdw(sock, addr):
    sock.sendall(("mdw 0x%08x\n" % addr).encode())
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
        m = re.search(rb"0x[0-9a-fA-F]+: ?([0-9a-fA-F]{8})", buf)
        if m:
            return int(m.group(1), 16)
    return 0


def mdw_buf(sock, addr, nbytes):
    out = b""
    for i in range((nbytes + 3) // 4):
        out += mdw(sock, addr + i * 4).to_bytes(4, "little")
    return out[:nbytes]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    syms = load_symbols(ELF)
    proc, sock = start_openocd()
    try:
        for i in range(n):
            tx = mdw(sock, syms["g_link_tx"])
            rx = mdw(sock, syms["g_link_rx"])
            rxl = mdw(sock, syms["g_link_rxlen"])
            aux = mdw(sock, syms["g_link_aux_high"])
            ticks = mdw(sock, syms["g_link_ticks"])
            auxlow = mdw(sock, syms["g_link_aux_low"])
            rxbuf = mdw_buf(sock, syms["g_link_rxbuf"], 64).split(b"\0")[0].decode("ascii", "replace")
            lasttx = mdw_buf(sock, syms["g_link_lasttx"], 32).split(b"\0")[0].decode("ascii", "replace")

            def s32(v):
                return v - (1 << 32) if v >= (1 << 31) else v

            imin = s32(mdw(sock, syms["g_link_ina_mv_min"]))
            imax = s32(mdw(sock, syms["g_link_ina_ma_max"]))
            print("t=%d  sent %d  rx_bytes %d  aux %d  aux_low %d  ticks %d  ina_min_mV %d  ina_max_mA %d  last_tx %r  last_rx %r" % (
                i, tx, rx, aux, auxlow, ticks, imin, imax, lasttx, rxbuf))
            time.sleep(1.0)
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
