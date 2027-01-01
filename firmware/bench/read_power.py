#!/usr/bin/env python3
"""Read the power-stage bench-test slots over SWD (board runs build/power_test.bin)."""
import os
import re
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ELF = os.path.join(HERE, "..", "build", "power_test.elf")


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


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    syms = load_symbols(ELF)
    proc, sock = start_openocd()
    try:
        print("power-stage bench: INA219 (5 V rail) + PA4 (battery) + VREFINT (3.3 V rail)")
        print("  t   ina_mV  ina_mA   vdd_mV   bat_mV  bat_adc  vref_adc  cal  ticks  err")
        for i in range(n):
            vals = {k: mdw(sock, syms[k]) for k in (
                "g_pw_ina_bus_mv", "g_pw_ina_ma", "g_pw_vdd_mv", "g_pw_bat_mv",
                "g_pw_adc_bat", "g_pw_adc_vref", "g_pw_vref_cal", "g_pw_ticks",
                "g_pw_ina_errors", "g_pw_ina_status")}
            print("  %d  %7d %7d  %7d  %7d  %7d   %7d  %4d %5d  %3d  iana_init=%d" % (
                i, vals["g_pw_ina_bus_mv"], vals["g_pw_ina_ma"], vals["g_pw_vdd_mv"],
                vals["g_pw_bat_mv"], vals["g_pw_adc_bat"], vals["g_pw_adc_vref"],
                vals["g_pw_vref_cal"], vals["g_pw_ticks"], vals["g_pw_ina_errors"],
                vals["g_pw_ina_status"]))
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
