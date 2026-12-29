import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';
import {setHound,houndEyes} from './hound-garage.js';
registerHooks({resolve(id,ctx,next){return id==='three'?{shortCircuit:true,url:new URL('../../game-export/lib/three.module.js',import.meta.url).href}:next(id,ctx)}});
globalThis.self=globalThis;
globalThis.createImageBitmap=async blob=>{
 const raw=Buffer.from(await blob.arrayBuffer());
 return {width:raw.readUInt32BE(16),height:raw.readUInt32BE(20)};
};
const {GLTFLoader}=await import('../../game-export/lib/loaders/GLTFLoader.js');
for(const file of ['hound-silver','hound-gold','turbobreak-suv-garage-hound','turbobreak-suv-drive-hound']){
 const b=readFileSync(file+'.glb');
 const {scene}=await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 const h=scene.getObjectByName('Emblem_Hound'),e=scene.getObjectByName('Emblem_Hound_Eyes');
 const dog=h.children.find(x=>x.material?.name?.match(/Hound_(Silver|Gold)/));
 assert.equal(e.parent===h,true);
 assert.equal(e.material.emissiveIntensity,0);
 const map=dog.material.normalMap;
 assert.equal(map.image.width,file.includes('drive')?1024:2048);
 const lights=houndEyes(scene);
 lights.start();
 for(let i=0;i<120;i++)lights.update(1/60);
 assert.ok(e.material.emissiveIntensity>5.9);
 for(const finish of ['gold','silver']){
  setHound(scene,finish);
  assert.equal(dog.material.roughness,finish==='gold'?.192:.188);
  assert.ok(dog.material.normalMap===map);
  assert.equal(e.material.name,'Hound_Eyes');
  assert.ok(e.material.emissiveIntensity>5.9);
 }
 lights.stop();
 for(let i=0;i<120;i++)lights.update(1/60);
 assert.ok(e.material.emissiveIntensity<.001);
 console.log(file,'finish + ignition passed');
}
