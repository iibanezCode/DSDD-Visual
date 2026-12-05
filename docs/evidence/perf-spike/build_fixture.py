"""Build an isolated DSDD product at scale with the real harness (read-only for DSDD itself).

Usage: DSDD=<checkout> python build_fixture.py OUT_DIR PROPOSALS TASKS_PER_PROPOSAL
Creates OUT_DIR/{docs,server,client,state}. Never touches ~/.local/state/dsdd.
Executing tasks per proposal: T01(server) implemented, T03(server) planned (first proposal also
T01 integrated and one blocking finding on T03).
"""
import json, os, sys, shutil, time
from pathlib import Path
DSDD = Path(os.environ.get("DSDD", "/Users/igoribanez/Documents/Personal/DSDD"))
sys.path[:0] = [str(DSDD / "tests"), str(DSDD / "src")]
import unittest
import test_workflow as tw
from dsdd import git
from dsdd.storage import yaml_bytes

OUT = Path(sys.argv[1]).resolve(); P = int(sys.argv[2]); N = int(sys.argv[3])
NAMES = ["ALPHA", "BETA", "GAMMA", "DELTA", "EPSILON", "ZETA"]

JUNIT = """from pathlib import Path
from service import status
assert status() == "ready"
cases = "".join(f'<testcase classname="Service" name="test_{m}_001"/>' for m in %r)
Path("report.xml").write_text("<testsuite>" + cases + "</testsuite>")
""" % (NAMES[:P],)


class Build(tw.WorkflowTests):
    def setUp(self):
        shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
        self.home = OUT; self.docs = OUT / "docs"; self.server = OUT / "server"
        self.client = OUT / "client"; self.state = OUT / "state"
        for path in (self.docs, self.server, self.client):
            path.mkdir()
            git.run(path, "init", "--initial-branch=main")
            git.run(path, "config", "user.name", "Fixture"); git.run(path, "config", "user.email", "f@example.test")
        self.manifest = self.input("product.yaml", {
            "schema": 1, "product": "scale", "docs": "docs", "actor": "Release owner",
            "repos": [{"name": n, "path": pth, "integration": "main", "stack": "python",
                       **({"platform": pl[0]} if pl else {}), **({"suites": tw.SUITES["suites"]} if n == "server" else {})}
                      for n, pth, pl in [("docs", ".", []), ("server", "../server", ["API"]), ("client", "../client", ["Device"])]]})
        self.calls = []; self.handler = self.agent

    def agent(self, role, inputs, cwd):
        r = super().agent(role, inputs, cwd)
        for f in r["files"]:
            if f["path"] == "run_tests.py": f["content"] = JUNIT
        return r

    def runTest(self):
        t0 = time.time()
        self.cli("setup", "--manifest", self.manifest, "--confirm")
        for i in range(P):
            m = NAMES[i]; ref = m.lower()
            tasks = []
            for k in range(1, N + 1):
                t = {"id": f"T{k:02d}", "title": f"{m} task {k}", "repo": "server" if k % 2 else "client", "cases": [f"{m}-001"]}
                if k > 4 and k % 5 == 0: t["depends_on"] = [f"T{k-2:02d}"]
                tasks.append(t)
            ag = self.input(f"{ref}-agreement.yaml", {
                "title": f"{m} proposal", "objective": f"Scale {m}", "new_spec_modules": {m: m.title()},
                "tasks": tasks,
                "points": [{"case": f"{m}-001", "id": "api", "mode": "automated", "platform": "API", "steps": "s", "expected": "e",
                            "participants": ["server"], "tests": [{"repo": "server", "suite": "default", "classname": "Service", "name": f"test_{m}_001"}]},
                           {"case": f"{m}-001", "id": "device", "mode": "manual", "platform": "Device", "steps": "s", "expected": "e", "participants": ["client"]}]})
            delta = self.input(f"delta_{m}.md", tw.SPEC.replace("CORE", m).replace("## 4. Functional requirements", f"## {m}"))
            self.cli("propose", ref, "--file", ag, "--delta", delta)
            self.cli("propose", ref, "--freeze")
        print("frozen", round(time.time() - t0, 1), flush=True)
        for i in range(P):
            m = NAMES[i]; ref = m.lower()
            for tid, implement in (("T01", True), ("T03", False)):
                plan = self.input(f"{ref}-{tid}.yaml", {
                    "phases": [{"id": "skeleton", "goal": "g", "paths": ["service.py", "run_tests.py"]}],
                    "verification_parts": [{"case": f"{m}-001", "mode": "automated", "tests": [{"repo": "server", "suite": "default", "classname": "Service", "name": f"test_{m}_001"}]}],
                    "evidence": [{"requirement": f"{m}-R01", "path": "service.py", "line": 1, "symbol": "status"}]})
                self.cli("plan", ref, tid, "server", "--file", plan, "--close")
                if implement: self.cli("implement", ref, tid, "server")
            if i == 0:
                self.cli("integrate", ref, "T01", "server", "--approve", self.approval_for(ref))
                self.cli("finding", ref, "T03", "server", "--summary", "Blocking finding", "--evidence", "e", "--blocking")
            print("executed", ref, round(time.time() - t0, 1), flush=True)

    def approval_for(self, ref):
        return self.cli("integrate", ref, "T01", "server", exit=3)["approval"]


if __name__ == "__main__":
    r = unittest.TextTestRunner(verbosity=0).run(unittest.TestSuite([Build()]))
    sys.exit(0 if r.wasSuccessful() else 1)
