#!/usr/bin/env python3
"""Read the microSD bench-test result slots over SWD (board runs build/sd_test.bin)."""
import os
import re
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ELF = os.path.join(HERE, "..", "build", "sd_test.elf")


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
        for n in ("g_sd_stage", "g_sd_r1_cmd0", "g_sd_r1_cmd8", "g_sd_cmd8_val",
                  "g_sd_acmd41_tries", "g_sd_r1_ready", "g_sd_ocr", "g_sd_ccs",
                  "g_sd_type", "g_sd_errors", "g_sd_init_ok", "g_sd_reads",
                  "g_sd_idle_pb", "g_sd_idle_pa"):
            vals[n] = mdw(sock, syms[n])
        scan = [mdw(sock, syms["g_sd_scan"] + i * 4) for i in range(6)]
        cid = mdw_buf(sock, syms["g_sd_cid"], 16)
        csd = mdw_buf(sock, syms["g_sd_csd"], 16)

        print("stage           %d" % vals["g_sd_stage"])
        print("init_ok         %d" % vals["g_sd_init_ok"])
        print("errors          %d" % vals["g_sd_errors"])
        print("CMD0  R1        0x%02X" % (vals["g_sd_r1_cmd0"] & 0xFF))
        print("CMD8  R1        0x%02X  arg_echo 0x%08X" % (vals["g_sd_r1_cmd8"] & 0xFF, vals["g_sd_cmd8_val"]))
        print("ACMD41 tries    %d  final R1 0x%02X" % (vals["g_sd_acmd41_tries"], vals["g_sd_r1_ready"] & 0xFF))
        print("OCR             0x%08X  CCS %d  type %d" % (vals["g_sd_ocr"], vals["g_sd_ccs"], vals["g_sd_type"]))
        names = ["SPI2 PB12-15 m0", "SPI2 PB12-15 m3", "SPI1 PA4 m0", "SPI1 PA4 m3",
                 "SPI1 PA15 m0", "SPI1 PA15 m3"]
        for i, nm in enumerate(names):
            print("scan %-16s R1 0x%02X tries %d" % (nm, scan[i] & 0xFF, scan[i] >> 8))
        print("idle PB12-15 0x%X   PA4-7 0x%X" % (vals["g_sd_idle_pb"] & 0xF, vals["g_sd_idle_pa"] & 0xF))
        print("CID             %s" % cid.hex())
        print("CSD             %s" % csd.hex())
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
