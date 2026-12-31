"""Check locked inline assembly in Frida's internal x86-64 CModule compiler."""

import platform
import subprocess
import sys

import frida


SCRIPT = r"""
rpc.exports = {
  run() {
    const counter = Memory.alloc(4);
    counter.writeS32(41);
    const module = new CModule(`

int increment(volatile int *counter) {
  int delta = 1;
  __asm__ __volatile__("lock; xaddl %0, %1"
      : "+r"(delta), "+m"(*counter)
      :
      : "memory", "cc");
  return delta;
}
`, {}, { toolchain: 'internal' });
    const increment = new NativeFunction(module.increment, 'int', ['pointer']);
    const previous = increment(counter);
    return { previous, current: counter.readS32() };
  }
};
"""


def main():
    if platform.machine().lower() not in {"amd64", "x86_64"}:
        raise SystemExit("This reproducer needs an x86-64 Python process.")

    print(f"Frida {frida.__version__} | {platform.system()} {platform.machine()}")
    with subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ) as child:
        try:
            session = frida.attach(child.pid)
            try:
                script = session.create_script(SCRIPT)
                script.load()
                result = script.exports_sync.run()
            finally:
                session.detach()
        except frida.RPCException as error:
            print(error, file=sys.stderr)
            return 1
        finally:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()

    print(result)
    return 0 if result == {"previous": 41, "current": 42} else 1


if __name__ == "__main__":
    sys.exit(main())
