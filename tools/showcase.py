"""Live competition sequence. Launch this in the already-running app container."""
import argparse
import subprocess
import sys
import time
from app.engine import active_version,set_version
from tools.demo import call

def command(*args,expected=0):
    print("$ python",*args,flush=True)
    p=subprocess.run([sys.executable,*args])
    if p.returncode!=expected:raise SystemExit(f"Expected exit {expected}; got {p.returncode}")
    print(f"Exit {p.returncode} (expected).",flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument("--auto",action="store_true");args=p.parse_args()
    def cue(label):
        if not args.auto:input(f"\nEnter to show {label} > ")
        print("\n"+label.upper(),flush=True)
    initial=active_version()
    try:
        set_version("1.1")
        cue("container and HTTP answers")
        command("-m","tools.demo","version");command("-m","tools.demo","examples")
        cue("broken pipeline and automated tests")
        command("-m","tools.build","--check-only","--input","data/bad_missing_source.json",expected=2)
        command("-m","pytest","-q","-p","no:cacheprovider")
        cue("paired wording check and live service signal")
        command("-m","tools.evaluate");command("-m","tools.demo","metrics")
        cue("rollback and restore")
        for version in ("1.0","1.1"):
            start=time.perf_counter()
            set_version(version);a=call("/ask","What is a permission number?")
            assert a["version"]==version and a["status"]==("refer" if version=="1.0" else "answer")
            print(f"Release {version} | {a['status']} | request verified in {time.perf_counter()-start:.3f} s",flush=True)
    finally:set_version(initial)

if __name__=="__main__":main()
