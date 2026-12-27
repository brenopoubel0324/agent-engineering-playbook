// Run at the repository root with Node 20+ and Python on PATH.
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const lab = require("../../docs/engine.js");
const python = process.env.LAB_PYTHON || "python";
const script = `
from decisions import Job, Interval, schedule
import json
jobs = [Job("package",8,"mobile"),Job("lint",1,"mobile"),
        Job("watch",2,"wear","watch"),Job("tile",2,"tiles","watch"),
        Job("read",0,read_only=True)]
queues = [[[reason,free] for _,reason,free in schedule(jobs,f,m)]
          for f in range(61) for m in (0,10,30,40)]
samples = [Interval(h,3000000,3000000-c*1000,4).summarize()
           for h in range(1,5) for c in range(49)]
print(json.dumps([queues,samples]))
`;
const [queues, samples] = JSON.parse(execFileSync(python, ["-B", "-c", script], {cwd: "demo", encoding: "utf8"}));
for (let f=0; f<=60; f++) for (const margin of [0,10,30,40]) {
  assert.deepEqual(lab.capacity(f,margin).map(j=>[j.reason,j.free]),queues.shift());
}
for (let h=1; h<=4; h++) for (let c=0;c<=48;c++) {
  const s = lab.battery(c,h,4);
  assert.deepEqual([s.charge,s.current,s.energy],samples.shift());
}
assert.throws(()=>lab.battery(2,0,1));
assert.throws(()=>lab.capacity(-1,10));
assert.equal(lab.recovery(5,"single").late,false);
assert.equal(lab.recovery(6,"duplicate").late,true);
assert.equal(lab.recovery(6,"duplicate").sends,1);
assert.equal(lab.recovery(6,"conflict").accepted,null);
for (const choice of ["A","B"]) assert.equal(lab.recovery(6,"conflict",choice).accepted,choice);
assert.throws(()=>lab.recovery(6,"conflict","C"));
console.log("244 queue and 196 battery comparisons passed. Recovery checks passed.");
