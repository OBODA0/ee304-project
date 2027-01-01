#!/usr/bin/env python3
"""Read the E22 LoRa bench-test result slots over SWD (board runs build/e22_test.bin)."""
import os
import re
import socket
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ELF = os.path.join(HERE, "..", "build", "e22_test.elf")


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


BAUD = [1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200]
AIR = {0x02: "2.4k", 0x03: "4.8k", 0x04: "9.6k", 0x05: "19.2k", 0x06: "38.4k", 0x07: "62.5k"}
PKT = {0: "240", 1: "128", 2: "64", 3: "32"}
TXP = {0: "30 dBm (level0)", 1: "27 dBm (level1)", 2: "24 dBm (level2)", 3: "21 dBm (level3)"}


def main():
    syms = load_symbols(ELF)
    proc, sock = start_openocd()
    try:
        stage = mdw(sock, syms["g_e22_stage"])
        aux = mdw(sock, syms["g_e22_aux_idle"])
        aux_low = mdw(sock, syms["g_e22_aux_seen_low"])
        aux_pd = mdw(sock, syms["g_e22_aux_pd"])
        aux_s0 = mdw(sock, syms["g_e22_aux_s0"])
        aux_s1 = mdw(sock, syms["g_e22_aux_s1"])
        cfglen = mdw(sock, syms["g_e22_cfglen"])
        cfg_ok = mdw(sock, syms["g_e22_cfg_ok"])
        raw = mdw_buf(sock, syms["g_e22_cfgraw"], 12)
        fwlen = mdw(sock, syms["g_e22_fwlen"])
        fw = mdw_buf(sock, syms["g_e22_fw"], 40)

        print("stage            %d" % stage)
        print("AUX idle         %d   (dropped on mode change: %d)" % (aux, aux_low))
        print("AUX pull-down    %d   (1 = module drives AUX)" % aux_pd)
        print("AUX after M1=1   %d (1ms)  %d (6ms)" % (aux_s0, aux_s1))
        print("C1 00 09 reply   %d bytes  %s   ok=%d" % (cfglen, raw.hex(), cfg_ok))
        print("firmware         %r" % fw.split(b"\0")[0].decode("ascii", "replace"))

        if cfg_ok:
            c = mdw_buf(sock, syms["g_e22_cfg"], 9)
            reg0, reg1, reg2 = c[3], c[4], c[5]
            print()
            print("address          0x%04X" % ((c[0] << 8) | c[1]))
            print("netId            %d" % c[2])
            print("uart baud        %d" % BAUD[(reg0 >> 5) & 7])
            print("parity           %s" % ["8N1", "8O1", "8E1", "8N1"][(reg0 >> 3) & 3])
            print("air rate         %s" % AIR.get(reg0 & 7, hex(reg0 & 7)))
            print("packet size      %s" % PKT.get((reg1 >> 6) & 3, "?"))
            print("ambient rssi     %d" % ((reg1 >> 5) & 1))
            print("software mswitch %d" % ((reg1 >> 2) & 1))
            print("tx power         %s" % TXP.get(reg1 & 3, "?"))
            print("channel          %d  -> %.3f MHz" % (reg2, 410.125 + reg2))
            print("config hex       %s" % c.hex())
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
