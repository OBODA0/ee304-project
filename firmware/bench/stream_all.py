#!/usr/bin/env python3
"""Live monitor of every wired module over the ST-LINK SWD link.

Reads the RAM slots that firmware/bench/all_test.c updates (GPS NMEA parse,
GY-63/MS5611 barometer, INA219 monitor) and prints one table row per second.

Starts its own OpenOCD (SWD, 1 MHz), connects to its telnet server (port 4444)
and polls the RAM slots.

Usage (from the firmware/ directory, board running build/all_test.bin):
    python3 bench/stream_all.py           # table only
    python3 bench/stream_all.py --nmea    # also show the last NMEA sentence
"""
import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ELF = os.path.join(HERE, "..", "build", "all_test.elf")

CHIP_NAMES = {0: "?", 1: "MS5611", 2: "MS5607"}

HEADER = ("time      up   fix sats   nsv          lat           lon   alt_m  press_hPa "
          "temp_C  chip     bus_mV    mA   gga  bad  err  ant")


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
        ["openocd",
         "-f", "interface/stlink.cfg", "-c", "transport select hla_swd",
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


def s32(v):
    return v - (1 << 32) if v & 0x80000000 else v


def main():
    show_nmea = "--nmea" in sys.argv
    syms = load_symbols(ELF)
    need = ["g_gps_lines", "g_gps_gga", "g_gps_rmc", "g_gps_fix", "g_gps_sats",
            "g_gps_lat_e7", "g_gps_lon_e7", "g_gps_alt_cm", "g_gps_bad",
            "g_gps_last", "g_baro_press_pa", "g_baro_temp_c_x100",
            "g_baro_errors", "g_ina_bus_mv", "g_ina_ma",
            "g_ina_errors", "g_uptime_s", "g_ms_chip",
            "g_ubx_numsv", "g_ubx_gpsfix", "g_ubx_ant_status", "g_ubx_ver"]
    missing = [n for n in need if n not in syms]
    if missing:
        raise SystemExit("missing symbols in %s: %s" % (ELF, ", ".join(missing)))

    proc, sock = start_openocd()
    print("EE304 bench live monitor over ST-LINK SWD (1 Hz) - Ctrl-C to stop")
    print(HEADER)
    print("-" * len(HEADER))
    try:
        while True:
            up = mdw(sock, syms["g_uptime_s"])
            fix = mdw(sock, syms["g_gps_fix"])
            sats = mdw(sock, syms["g_gps_sats"])
            lat = s32(mdw(sock, syms["g_gps_lat_e7"]))
            lon = s32(mdw(sock, syms["g_gps_lon_e7"]))
            alt = s32(mdw(sock, syms["g_gps_alt_cm"])) / 100.0
            gga = mdw(sock, syms["g_gps_gga"])
            bad = mdw(sock, syms["g_gps_bad"])
            press = s32(mdw(sock, syms["g_baro_press_pa"])) / 100.0
            temp = s32(mdw(sock, syms["g_baro_temp_c_x100"])) / 100.0
            chip = CHIP_NAMES.get(mdw(sock, syms["g_ms_chip"]), "?")
            mv = s32(mdw(sock, syms["g_ina_bus_mv"]))
            ma = s32(mdw(sock, syms["g_ina_ma"]))
            err = mdw(sock, syms["g_baro_errors"]) + mdw(sock, syms["g_ina_errors"])
            now = datetime.now().strftime("%H:%M:%S")
            lat_s = "%+.7f" % (lat / 1e7) if lat else "-"
            lon_s = "%+.7f" % (lon / 1e7) if lon else "-"
            nsv = mdw(sock, syms["g_ubx_numsv"])
            ufix = mdw(sock, syms["g_ubx_gpsfix"])
            ant = mdw(sock, syms["g_ubx_ant_status"])
            ant_s = {0: "init", 1: "?", 2: "OK", 3: "SHORT", 4: "OPEN"}.get(ant, "?")
            print("%s %4d  %4d %4d  %4d %12s %12s  %6.2f  %9.2f  %6.2f  %-7s  %6d  %4d  %4d %4d  %3d  %-5s" % (
                now, up, fix, sats, nsv, lat_s, lon_s, alt, press, temp, chip, mv, ma, gga, bad, err, ant_s))
            if show_nmea:
                line = mdw_buf(sock, syms["g_gps_last"], 96).split(b"\0")[0].decode("ascii", "replace")
                print("           NMEA: %s" % (line if line else "-"))
            sys.stdout.flush()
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
