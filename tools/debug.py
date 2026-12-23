"""PINE control for the project PCSX2 and offline state inspection."""
import argparse
import ctypes
from datetime import datetime
import os
from pathlib import Path
import re
import socket
import struct
import shutil
import subprocess
import time
import zipfile

EMU = Path("work/emulator/pcsx2").resolve()
STATES = EMU.parent / "states"
PORT = int(os.getenv("AO_PINE_PORT", 28153))
SERIAL = "SCPS-15110"
from vwf import PAD, MASK, TICK
BUTTONS = dict(select=0x100, start=0x800, up=0x1000, right=0x2000, down=0x4000,
               left=0x8000, l2=1, r2=2, l1=4, r1=8, triangle=16, circle=32, cross=64, square=128)


def check_owner():
    # Check the PID that owns the listening socket before sending PINE commands.
    lines = subprocess.check_output(["netstat", "-ano", "-p", "tcp"]).decode(errors="replace")
    pids = {ln.split()[-1] for ln in lines.splitlines() if re.search(rf":{PORT}\s+\S+:0\s", ln)}
    if len(pids) != 1:
        raise RuntimeError(f"Expected one listener on {PORT}")
    pid = int(pids.pop())
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = ctypes.c_void_p
    handle = ctypes.c_void_p(kernel.OpenProcess(4096, False, pid))
    buf = ctypes.create_unicode_buffer(32768)
    try:
        if not handle or not kernel.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(ctypes.c_uint(len(buf)))):
            raise ctypes.WinError(ctypes.get_last_error())
        exe = buf.value
    finally:
        if handle:
            kernel.CloseHandle(handle)
    if Path(exe) != EMU / "pcsx2-qt.exe":
        raise RuntimeError("Another application owns the port")


class Pine:
    def __init__(self):
        check_owner()
        self.sock = socket.create_connection(("127.0.0.1", PORT), 12)
        self.stream = self.sock.makefile("rb")
        self.serial = self.command(b"\x0c")[4:].rstrip(b"\0").decode()
        if self.serial != SERIAL:
            raise RuntimeError(f"Expected {SERIAL}, got {self.serial!r}")

    def command(self, payload):
        self.sock.sendall(struct.pack("<I", len(payload) + 4) + payload)
        size, status = struct.unpack("<IB", self.stream.read(5))
        if status or not 5 <= size <= 0x100000:
            raise RuntimeError("PINE command failed")
        data = self.stream.read(size - 5)
        if len(data) != size - 5:
            raise EOFError("Short PINE response")
        return data

    def read(self, address, size):
        if address < 0 or size < 1 or address + size > 0x2000000:
            raise ValueError("Outside EE RAM")
        start = address & ~7
        data = bytearray()
        for i in range(start, address + size, 2048):
            data.extend(self.command(b"".join(struct.pack("<BI", 3, p)
                for p in range(i, min(i + 2048, address + size), 8))))
        return data[address - start:address - start + size]

    def restore(self, stem, apply):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", stem): raise ValueError(stem)
        state = STATES / (stem + ".p2s")
        crc = self.command(b"\x0d")[4:].rstrip(b"\x00").decode()
        if not re.fullmatch("[0-9a-fA-F]{8}",crc):raise ValueError(crc)
        target = EMU / "sstates" / (SERIAL+" ("+crc+").08.p2s")
        control=ram(state)
        import kerning
        for start,n in [(0x1a4eec,0x80),(0x213d4c,8),(0x23ece8,4),(0x386948,0x1b8),(0x386b00,0x1989),*kerning.RANGES]:
            if control[start:start+n]!=self.read(start,n):
                raise RuntimeError("State and live build differ at "+hex(start))
        import font_bank
        for start,n in [(0x1a58f0,0x310),(font_bank.TABLE,font_bank.SIZE-font_bank.OFFSET)]:
            if control[start:start+n]!=self.read(start,n):
                raise RuntimeError("State and live font data differ at "+hex(start))
        print(state,"->",target)
        if apply:
            if target.exists():
                backup=datetime.now().strftime("%Y%m%d_%H%M%S_%f_slot8.p2s")
                shutil.copyfile(target,STATES/backup)
            shutil.copyfile(state,target)
            self.command(b"\x0a\x08")

    def press(self, name):
        if self.read(PAD, 4) != struct.pack("<I", 0x3c08001a):
            raise ValueError("Use the debug ELF for virtual input")
        def set_mask(bits):
            self.command(struct.pack("<BIH", 5, MASK, bits))
        try:
            set_mask(BUTTONS[name])
            old = struct.unpack("<I", self.read(TICK, 4))[0]
            for _ in range(250):
                tick = struct.unpack("<I", self.read(TICK, 4))[0]
                if (tick-old) & 0xffffffff >= 6:
                    return
                time.sleep(.01)
            raise TimeoutError("No pad polling")
        finally:
            set_mask(0)

    def wait_tick(self, threshold, timeout):
        """The debug ELF increments this counter on pad polls, not movie frames."""
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            if self.read(PAD,4)==struct.pack('<I',0x3c08001a):
                tick=struct.unpack('<I',self.read(TICK,4))[0]
                if tick>=threshold:
                    print('Pad poll',tick)
                    return
            time.sleep(.08)
        raise TimeoutError('Pad poll threshold not reached')

    def capture(self, label, keep):
        if not re.fullmatch("[A-Za-z0-9_-]+", label):
            raise ValueError(label)
        name = datetime.now().strftime("%Y%m%d_%H%M%S_%f_") + label
        target = Path("work/ui") / (name + ".png")
        target.parent.mkdir(parents=True, exist_ok=True)
        def find():
            return list((EMU / "sstates").glob(SERIAL+"*.09.p2s"))
        prev = {p: p.stat().st_mtime_ns for p in find()}
        self.command(b"\x09\x09")
        for _ in range(400):
            time.sleep(.1)
            for path in find():
                try:
                    if path.stat().st_mtime_ns == prev.get(path):
                        continue
                    with zipfile.ZipFile(path) as z:
                        png = z.read("Screenshot.png")
                    if keep:
                        STATES.mkdir(exist_ok=True)
                        (STATES / (name + ".p2s")).write_bytes(path.read_bytes())
                    target.write_bytes(png)
                    print(target)
                    return
                except (OSError, zipfile.BadZipFile, KeyError):
                    continue
        raise TimeoutError("No new state in slot 9")


def ram(file):
    with zipfile.ZipFile(file) as z:
        return z.read("eeMemory.bin")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["status","read","shot","save","press","ram","gs","diff","load","restore","reset"])
    p.add_argument("args", nargs="*")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--at-tick",type=int)
    p.add_argument("--timeout",type=int,default=120)
    a = p.parse_args()
    op, args = a.action, a.args
    if a.at_tick is not None and (op not in ('shot','save') or a.at_tick<0 or a.timeout<1):
        p.error('Use --at-tick with shot or save and a positive timeout')
    if op == "diff":
        left, right = (ram(x) for x in args[:2])
        lo, hi = [int(x, 0) for x in args[2:]] or (0, len(left))
        count = 0
        for i in range(lo, hi, 4):
            if left[i:i+4] != right[i:i+4]:
                if count < 64:
                    print(hex(i), left[i:i+4].hex(), right[i:i+4].hex())
                count += 1
        print(count, "changed words")
    elif op in ("ram","gs"):
        with zipfile.ZipFile(args[0]) as z:
            data = z.read("eeMemory.bin" if op=="ram" else "GS.bin")
        print(len(data), "bytes to", args[1])
        if a.apply:
            with open(args[1], "xb") as f:
                f.write(data)
    else:
        client = Pine()
        print(client.serial, "PINE", PORT, client.command(b"\x08")[4:].decode().strip("\0"))
        if op == "read":
            print(client.read(*(int(x,0) for x in args)).hex(" ",4))
        elif op=="restore":
            client.restore(args[0],a.apply)
        elif op=="reset":
            if client.read(PAD,4)!=struct.pack("<I",0x3c08001a):raise RuntimeError("No debug hook")
            print("Clear virtual buttons at",hex(MASK))
            if a.apply:client.command(struct.pack("<BIH",5,MASK,0))
        elif op != "status":
            print(op, args, "apply" if a.apply else "preview", "pad threshold",a.at_tick)
            if a.apply:
                if a.at_tick is not None:client.wait_tick(a.at_tick,a.timeout)
                if op == "press":
                    for key in args:
                        client.press(key)
                        time.sleep(.5)
                elif op == "load":
                    client.command(b"\x0a\x09")
                else:
                    client.capture(args[0], op == "save")


