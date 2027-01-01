#!/usr/bin/env python3
"""Watch the user I/O bench test over SWD (board runs build/io_test.bin)."""
import os
import re
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ELF = os.path.join(HERE, "..", "build", "io_test.elf")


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
    syms = load_symbols(ELF)
    proc, sock = start_openocd()
    try:
        vals = {}
        for n in ("g_io_stage", "g_io_key_presses", "g_io_key_down", "g_io_ticks", "g_io_key_raw"):
            vals[n] = mdw(sock, syms[n])
        for _ in range(12):
            vals = {n: mdw(sock, syms[n]) for n in
                    ("g_io_stage", "g_io_key_presses", "g_io_key_down", "g_io_ticks", "g_io_key_raw")}
            print("stage %d  key_raw %d  key_down %d  presses %d  ticks %d" % (
                vals["g_io_stage"], vals["g_io_key_raw"], vals["g_io_key_down"],
                vals["g_io_key_presses"], vals["g_io_ticks"]))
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
