// Bake the same EZ Tree presets used by the interactive version into editable meshes.
import * as THREE from 'three'
import { writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
THREE.TextureLoader.prototype.load = () => new THREE.Texture()
const { Tree } = await import('@dgreenheck/ez-tree')
const result=[]
for (let i=0;i<7;i++) {
  const t=new Tree()
  t.loadPreset('Oak Medium')
  const {branch:b,leaves:l}=t.options
  t.options.seed=1276+i*427
  b.children[0]=i<4?6:8
  b.children[1]=4
  b.children[2]=i<4?1:3
  b.start[1]=.29+i*.025
  b.radius[0]=i<4?1.25:2
  b.length[0]=i%2?32:38
  b.gnarliness[0]=.024
  l.count=i<4?3:7
  l.size=i<4?9:5.5
  t.generate()
  result.push([t.branches,t.leaves].map(m=>[m.verts.map(x=>+x.toFixed(4)),m.indices,m.uvs.map(x=>+x.toFixed(4))]))
}
const dir=new URL('cache/',import.meta.url)
mkdirSync(dir,{recursive:true})
writeFileSync(fileURLToPath(new URL('oak.json',dir)),JSON.stringify(result))
console.log('Oak meshes',result.map(a=>a.map(x=>x[1].length/3)))
