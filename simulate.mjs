import {writeFileSync} from 'node:fs';

// Body frame is aligned with principal axes. Inputs are ideal body torques.
const inertia = [2, 3, 4]; // kg m^2
const rad = Math.PI / 180;
const dt = 0.02;
const cross = ([a,b,c],[x,y,z]) => [b*z-c*y,c*x-a*z,a*y-b*x];
const magnitude = v => Math.hypot(...v);
const save = (name, content) => writeFileSync(new URL(name, import.meta.url), content);
const rows = ['method case settle rmsAngle peakTorque energy'];
const history = ['t method scenario angle torque'];
for (const method of ['PP','LQR']) {
  // Gains act on angle and rate to command acceleration.
  const kp = method === 'PP' ? 0.16 : 0.25;
  const kd = method === 'PP' ? 0.8 : Math.sqrt(0.75);
  for (const scenario of ['nominal','mismatch','pulse']) {
    const J = inertia.map(j => j * (scenario === 'mismatch' ? 1.2 : 1));
    const torque = x => inertia.map((j,i) => -j*(kp*x[i]+kd*x[i+3]));
    function derivative(x, disturbance) {
      const [phi,theta,,p,q,r] = x;
      const s = Math.sin(phi), c = Math.cos(phi);
      const w = [p,q,r];
      const coupling = cross(w,w.map((v,i)=>v*J[i]));
      const acceleration = torque(x).map((u,i)=>(u+disturbance[i]-coupling[i])/J[i]);
      return [p+(q*s+r*c)*Math.tan(theta),q*c-r*s,(q*s+r*c)/Math.cos(theta),...acceleration];
    }
    let x = [8,-5,3,0,0,0].map(v=>v*rad);
    let lastOutside = -dt, sum = 0, energy = 0, peak = 0;
    const steps = Math.round(40/dt);
    for(let k=0;k<=steps;k++){
      const t=k*dt;
      const cos = x.slice(0,3).map(v=>Math.cos(v/2));
      const sin = x.slice(0,3).map(v=>Math.sin(v/2));
      const scalar = cos.reduce((a,b)=>a*b,1)+sin.reduce((a,b)=>a*b,1);
      const angle=2*Math.acos(Math.min(1,Math.abs(scalar)))/rad;
      const effort=magnitude(torque(x));
      const weight=(k===0 || k===steps) ? 0.5 : 1;
      if(angle>0.2) lastOutside=t;
      sum+=weight*angle**2*dt; energy+=weight*effort**2*dt; peak=Math.max(peak,effort);
      if(k%5===0) history.push([t,method,scenario,angle,effort].join(' '));
      if(k===steps) break;
      const d=scenario==='pulse' && k>=500 && k<750 ? [0.025,-0.02,0.015] : [0,0,0];
      const shift=(s,h)=>x.map((v,i)=>v+h*s[i]);
      const a=derivative(x,d), b=derivative(shift(a,dt/2),d);
      const c=derivative(shift(b,dt/2),d), f=derivative(shift(c,dt),d);
      x=x.map((v,i)=>v+dt*(a[i]+2*b[i]+2*c[i]+f[i])/6);
    }
    rows.push([method,scenario,...[lastOutside+dt,Math.sqrt(sum/40),peak,energy].map(v=>v.toFixed(4))].join(' '));
  }
}
save('metrics.dat',rows.join('\n')+'\n');
save('history.dat',history.join('\n')+'\n');
for(const method of ['PP','LQR']){
  const points=history.slice(1).map(line=>line.split(' ')).filter(r=>r[1]===method && r[2]==='pulse');
  save(method+'.dat','t angle torque\n'+points.map(r=>[r[0],r[3],r[4]].join(' ')).join('\n')+'\n');
}
