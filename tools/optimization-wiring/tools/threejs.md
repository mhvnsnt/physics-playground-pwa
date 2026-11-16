# Three.js (MIT)

- What it does: the live 3D renderer of the Physique Lab PWA — models,
  world, camera, touch, poke raycasts.
- Licence/cost: free, open-source (MIT). Already wired in the lab.
- Wiring in this pass: none changed — the senses/actuators module
  (`scripts/senses_actuators.js`) is written to sit alongside the
  Three.js scene (raycast on tap, orbit on drag, zoom on pinch, frame
  on double-tap) and is tested standalone with node; integration into
  the lab's scene is the integrated-build job's step, not claimed here.
