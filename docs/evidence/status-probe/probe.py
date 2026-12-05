import json, sys, os
sys.path.insert(0, "/Users/igoribanez/Documents/Personal/DSDD/tests")
sys.path.insert(0, "/Users/igoribanez/Documents/Personal/DSDD/src")
import unittest
from test_workflow import *
import test_workflow as tw

class Probe(tw.WorkflowTests):
    def runTest(self):
        out = Path(os.environ["PROBE_OUT"]); out.mkdir(exist_ok=True)
        def dump(name, data): (out / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
        self.cli("setup", "--manifest", self.manifest, "--confirm")
        agreement = self.input("agreement.yaml", {
            "title": "First delivery", "objective": "Ready status", "new_spec_modules": {"CORE": "Core"},
            "tasks": [{"id": "T01", "title": "Create the runner and status", "repo": "server", "cases": ["CORE-001"]},
                      {"id": "T02", "title": "Client", "repo": "client", "cases": ["CORE-001"], "depends_on": []},
                      {"id": "T03", "title": "Server follow-up", "repo": "server", "cases": ["CORE-001"], "depends_on": ["T01"]}],
            "points": [{"case": "CORE-001", "id": "api", "mode": "automated", "platform": "API",
                 "steps": "Request status", "expected": "Returns ready", "participants": ["server"],
                 "tests": [{"repo": "server", "suite": "default", "classname": "Service", "name": "test_CORE_001"}]},
                {"case": "CORE-001", "id": "device", "mode": "manual", "platform": "Device",
                 "steps": "Open", "expected": "Shows ready", "participants": ["client"]}]})
        delta = self.input("delta_CORE.md", SPEC.replace("## 4. Functional requirements", "## CORE"))
        self.cli("propose", "first", "--file", agreement, "--delta", delta)
        dump("1-draft-status", self.cli("status"))
        dump("1-draft-listing", {"state": sorted(str(p.relative_to(self.state)) for p in self.state.rglob("*") if p.is_file())})
        self.cli("propose", "first", "--freeze")
        dump("2-frozen-status", self.cli("status"))
        dump("2-state-files", {"state": sorted(str(p.relative_to(self.state)) for p in self.state.rglob("*") if p.is_file())})
        plan = self.input("server-plan.yaml", {
            "phases": [{"id": "skeleton", "goal": "g", "paths": ["service.py", "run_tests.py"]}],
            "verification_parts": [{"case": "CORE-001", "mode": "automated", "tests": [{"repo": "server", "suite": "default", "classname": "Service", "name": "test_CORE_001"}]}],
            "evidence": [{"requirement": "CORE-R01", "path": "service.py", "line": 1, "symbol": "status"}]})
        self.cli("plan", "first", "T01", "server", "--file", plan, "--close")
        dump("3-planned-status", self.cli("status"))
        import subprocess, time, hashlib
        def snap():
            h=hashlib.sha256()
            for root in (self.docs/".git", self.server/".git", self.client/".git", self.state):
                for p in sorted(root.rglob("*")):
                    if p.is_file() and "/locks/" not in str(p):
                        st=p.stat(); h.update(f"{p}{st.st_size}{st.st_mtime_ns}".encode())
            return h.hexdigest()
        before=snap(); t=time.time()
        pr=subprocess.run(["/Users/igoribanez/Documents/Personal/DSDD/.venv/bin/python","/Users/igoribanez/Documents/Personal/DSDD/scripts/workflow.py","--root",str(self.docs),"--state-dir",str(self.state),"--json","status"],capture_output=True,text=True)
        dump("3b-timing", {"seconds": time.time()-t, "unchanged": before==snap(), "rc": pr.returncode})
        # plan.yaml at task ref
        ref=subprocess.run(["git","-C",str(self.server),"for-each-ref","--format=%(refname)"],capture_output=True,text=True).stdout.split()
        dump("3c-refs", ref)
        for r in ref:
            if "tasks" in r or "dsdd" in r:
                o=subprocess.run(["git","-C",str(self.server),"show",f"{r}:docs/plans/first/T01/plan.yaml"],capture_output=True,text=True)
                if o.returncode==0: dump("3d-plan-yaml", {"ref": r, "yaml": o.stdout}); break
        # agent question during implement
        orig = self.handler
        def asks(role, inputs, cwd):
            r = orig(role, inputs, cwd)
            if role == "implement" and inputs.get("action") != "assess_plan":
                return {"status": "questions", "summary": "q", "files": [], "findings": [],
                        "questions": [{"id": "q1", "question": "Which port?", "evidence": "e", "recommendation": "8080"}]}
            return r
        self.handler = asks
        res = self.cli("implement", "first", "T01", "server", exit=3)
        dump("4-question-result", res)
        dump("4-question-status", self.cli("status"))
        ops = list((self.state / "operations").glob("*.json"))
        dump("4-operation-records", [json.loads(p.read_text()) for p in ops])
        # integrate approval wait
        self.handler = orig
        self.cli("implement", "first", "T01", "server")  # resumes? new op
        dump("5-implemented-status", self.cli("status"))
        res = self.cli("integrate", "first", "T01", "server", exit=3)
        dump("6-integrate-approval", res)
        dump("6-status-after-approval-request", self.cli("status"))
        dump("6-ops", [json.loads(p.read_text()) for p in (self.state/"operations").glob("*.json")])
        # product discovery from common folder (non-git)
        dump("7-layout", {"home": sorted(str(p.relative_to(self.home)) for p in self.home.iterdir())})

s = unittest.TestSuite([Probe()]); r = unittest.TextTestRunner(verbosity=1).run(s)
