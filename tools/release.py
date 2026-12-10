import argparse
from app.engine import VERSIONS, active_version, set_version

if __name__ == "__main__":
    p=argparse.ArgumentParser(description="Atomically switch the local model/index release")
    p.add_argument("version",choices=VERSIONS)
    v=p.parse_args().version
    previous=active_version()
    set_version(v)
    print(f"Active policy model: {previous} -> {v}")
