# Megami — measurements from the model itself

Plain note: this character is fictional. These numbers are measured from the 3D model's own geometry, for simulation realism in Physique Lab. They are not real-person medical data, and the weight is an estimate from mesh volume, not a weighed scale reading.

Measured from: `/home/hatch/workspace/hold-none-work/src/Megami.glb`
Note: the source measured here is a phone GLB copy, not the original blend, so the mesh is sparser and volume/weight may read low. The original blend, where one exists, should be re-measured for a fuller weight estimate.
Note: measured from a gltfpack-decoded copy of the original GLB, because the original uses Meshopt compression that this Blender build cannot load directly (missing libmeshoptimizer.so). The geometry is the same mesh; gltfpack warned that repacking quantized geometry may add a small quantization error, so treat these numbers as close, not exact to the millimetre.
Scale note: Units treated as metres.
Body mesh used: Mesh_0, Mesh_1, Mesh_10, Mesh_11, Mesh_12, Mesh_13, Mesh_14, Mesh_15, Mesh_16, Mesh_17, Mesh_18, Mesh_19, Mesh_2, Mesh_20, Mesh_21, Mesh_22, Mesh_23, Mesh_3, Mesh_4, Mesh_5, Mesh_6, Mesh_7, Mesh_8, Mesh_9

## Measurements (American units first)

- Height: 5 ft 3.1 in (160.4 cm for reference only)
- Bust: 35.3 inches
- Waist: 35.1 inches
- Hip: 49.8 inches
- Shoulder width: 8.1 inches
- Hip to ankle length (rig distance, not a tape inseam): 32.7 inches

## Ratios

- Bust-waist ratio: 1.01 (bust divided by waist)
- Waist-hip ratio: 0.70 (waist divided by hip)

## Weight estimate

- About 175 pounds (79.4 kg). Density range gives 169-187 pounds (76.6-84.7 kg).
- Method: body volume measured from mesh cross-section slices, times a standard human body density range of 950 to 1050 kilograms per cubic metre (central value 985). Allow about plus or minus 20 percent on top of that for the mesh method itself, because stylised meshes, multi-layer body meshes, and arms in some slices all shift the volume. This is not a scale reading.
- Mesh volume used: 0.0806 cubic metres.

## Not measurable from this mesh

- neck circumference: Neck slice did not give a clean loop in this mesh. Not guessed.
- thigh circumference: Mid-thigh slice did not give a clean per-leg loop in this mesh (leg groups are merged with the pelvis in this file). Not guessed.

## How these numbers were measured, in plain language

- Bust: the widest cross-section around the chest, at the chest bone height, measured as a loop around the body mesh only, arms left out.
- Waist: the narrowest cross-section between the chest and the hips, found by checking slices across that whole band and taking the smallest clean loop.
- Hip: the widest cross-section around the hips and buttocks, found by checking slices across the hip band and taking the largest clean loop.
- Height: feet to top of head on the body mesh, in a standing rest pose.
- Hip to ankle length: hip bone height minus ankle bone height, from the model's own rig. This is a rig distance, not a fashion tape inseam (which starts at the crotch, below the hip bone), so it reads longer than a tape inseam.
- Research basis, summarised: standard body measurement points (bust at the fullest chest point, waist at the natural waistline, hip at the widest buttock point) as used in standard anthropometry guides; waist-hip ratio is waist divided by hip, with lower ratios generally in the commonly cited healthy range for women (around 0.85 or below in World Health Organization guidance) — that range is a general health reference for real people, not a target for a fictional model; body volume and density estimation follows the standard approach of volume times density, with human body density near that of water (about 985 kilograms per cubic metre on average, ranging roughly 950 to 1050 depending on body fat and muscle). Sources named, not copied at length: World Health Organization waist circumference and waist-hip ratio guidance, standard anthropometry measurement practice, and standard body density references.
