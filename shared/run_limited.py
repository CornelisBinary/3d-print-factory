"""Run one heavy script in one of two slots shared by all agents on this PC.

    .venv\\Scripts\\python.exe -B shared\\run_limited.py script.py [arguments ...]

Exit code of the script is passed on; 99 means the memory limit was hit.
"""

import ctypes
import os
import subprocess
import sys
import time
from ctypes import wintypes as w

MEMORY_LIMIT_GB = 4
FREE_FOR_SECOND_GB = 2.0
CORES = (0x03F, 0xFC0)
MEMORY_EXIT = 99
GB = 1024 ** 3

k = ctypes.WinDLL("kernel32", use_last_error=True)
for name, result, arguments in (
        ("CreateMutexW", w.HANDLE, (w.LPVOID, w.BOOL, w.LPCWSTR)),
        ("WaitForSingleObject", w.DWORD, (w.HANDLE, w.DWORD)),
        ("WaitForMultipleObjects", w.DWORD, (w.DWORD, w.LPVOID, w.BOOL, w.DWORD)),
        ("ReleaseMutex", w.BOOL, (w.HANDLE,)),
        ("CreateJobObjectW", w.HANDLE, (w.LPVOID, w.LPCWSTR)),
        ("SetInformationJobObject", w.BOOL, (w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD)),
        ("QueryInformationJobObject", w.BOOL, (w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD, w.LPVOID)),
        ("AssignProcessToJobObject", w.BOOL, (w.HANDLE, w.HANDLE)),
        ("GetCurrentProcess", w.HANDLE, ()),
        ("CreateIoCompletionPort", w.HANDLE, (w.HANDLE, w.HANDLE, ctypes.c_size_t, w.DWORD)),
        ("GetQueuedCompletionStatus", w.BOOL, (w.HANDLE, w.LPVOID, w.LPVOID, w.LPVOID, w.DWORD)),
        ("GlobalMemoryStatusEx", w.BOOL, (w.LPVOID,))):
    function = getattr(k, name)
    function.restype, function.argtypes = result, arguments


class Limits(ctypes.Structure):
    _fields_ = [("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64), ("flags", w.DWORD),
                ("min_set", ctypes.c_size_t), ("max_set", ctypes.c_size_t), ("active", w.DWORD),
                ("affinity", ctypes.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD),
                ("io", ctypes.c_uint64 * 6), ("process_memory", ctypes.c_size_t), ("job_memory", ctypes.c_size_t),
                ("peak_process", ctypes.c_size_t), ("peak_job", ctypes.c_size_t)]


class Port(ctypes.Structure):
    _fields_ = [("key", w.LPVOID), ("port", w.HANDLE)]


class Memory(ctypes.Structure):
    _fields_ = [("length", w.DWORD), ("load", w.DWORD), ("total", ctypes.c_uint64), ("free", ctypes.c_uint64),
                ("rest", ctypes.c_uint64 * 5)]


def checked(value):
    if not value:
        raise ctypes.WinError(ctypes.get_last_error())
    return value


def free_gb():
    memory = Memory(length=ctypes.sizeof(Memory))
    checked(k.GlobalMemoryStatusEx(ctypes.byref(memory)))
    return memory.free / GB


def owned(result):
    """A mutex left behind by a dead process (abandoned) also counts as acquired."""
    return result in (0, 0x80)


def is_running(slot):
    if owned(k.WaitForSingleObject(slot, 0)):
        k.ReleaseMutex(slot)
        return False
    return True


def take_slot():
    # One starter at a time, so a slot held by another process always means a running job.
    start = checked(k.CreateMutexW(None, False, "Global\\3dfactory-start"))
    slots = [checked(k.CreateMutexW(None, False, f"Global\\3dfactory-slot-{i}")) for i in (1, 2)]
    k.WaitForSingleObject(start, 0xFFFFFFFF)
    result = k.WaitForMultipleObjects(2, (w.HANDLE * 2)(*slots), False, 0xFFFFFFFF)
    index = result & 0x7F
    while is_running(slots[1 - index]) and free_gb() < FREE_FOR_SECOND_GB:
        time.sleep(1)
    return start, slots[index], index


def make_job(index):
    job = checked(k.CreateJobObjectW(None, None))
    limits = Limits(flags=0x2000 | 0x200 | 0x20 | 0x10, affinity=CORES[index], priority=0x4000,
                    job_memory=int(MEMORY_LIMIT_GB * GB))
    checked(k.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits)))
    port = checked(k.CreateIoCompletionPort(w.HANDLE(-1), None, 0, 1))
    link = Port(None, port)
    checked(k.SetInformationJobObject(job, 7, ctypes.byref(link), ctypes.sizeof(link)))
    # The runner joins the job itself, so every child starts inside it and dies with it.
    checked(k.AssignProcessToJobObject(job, k.GetCurrentProcess()))
    return job, port


def hit_limit(port):
    message, key, detail = w.DWORD(), ctypes.c_size_t(), w.LPVOID()
    hit = False
    while k.GetQueuedCompletionStatus(port, ctypes.byref(message), ctypes.byref(key), ctypes.byref(detail), 0):
        hit |= message.value in (9, 10)
    return hit


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    asked = time.time()
    start, slot, index = take_slot()
    job, port = make_job(index)
    began = time.time()
    environment = dict(os.environ, OPENBLAS_NUM_THREADS="2", PYTHONIOENCODING="utf-8")
    process = subprocess.Popen([sys.executable, "-B", *sys.argv[1:]], env=environment)
    k.ReleaseMutex(start)
    code = process.wait()
    used = Limits()
    checked(k.QueryInformationJobObject(job, 9, ctypes.byref(used), ctypes.sizeof(used), None))
    over = hit_limit(port)
    print(f"[run_limited] slot {index + 1}: waited {began - asked:.0f} s, ran {time.time() - began:.0f} s, "
          f"peak {used.peak_job / GB:.2f} GB, code {code}", flush=True)
    if over:
        print(f"[run_limited] MEMORY LIMIT of {MEMORY_LIMIT_GB} GB hit. This is not a fault in the shape.", flush=True)
        code = MEMORY_EXIT
    k.ReleaseMutex(slot)
    sys.exit(code)


if __name__ == "__main__":
    main()
