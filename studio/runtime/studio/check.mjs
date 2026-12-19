for (const pkg of ['@dimforge/rapier3d-compat','@babylonjs/core','@sparkjsdev/spark','remotion','@remotion/renderer']) {
try {const m=await import(pkg);
if(pkg.includes('rapier')) {await m.init();const w=new m.World({x:0,y:-9.8,z:0});const b=w.createRigidBody(m.RigidBodyDesc.dynamic());w.createCollider(m.ColliderDesc.ball(0.2),b);w.step();if(!(b.translation().y<0))throw Error('gravity');w.free()}
if(pkg.includes('babylon')) {const e=new m.NullEngine(); const s=new m.Scene(e);m.MeshBuilder.CreateBox("test",{},s);if(!s.meshes.length)throw Error('mesh');e.dispose()}
console.log(pkg,Object.keys(m).length)}catch(e){console.error(pkg,e.message);process.exitCode=1}}
