# Jessy 2.0 — measurements from the model itself

Plain note: this character is fictional. These numbers are measured from the 3D model's own geometry, for simulation realism in Physique Lab. They are not real-person medical data, and the weight is an estimate from mesh volume, not a weighed scale reading.

Measured from: `/home/hatch/workspace/bare-base-work/jessy/jessy_bare.blend`
Bare-base variant used for measurement so clothing does not inflate bust/waist/hip; original is Jessy_v2.blend, clothed original kept
Scale note: Units treated as metres.
Body mesh used: Jessy.Body

## Measurements (American units first)

- Height: 4 ft 4.1 in (132.4 cm for reference only)
  - Note: this file stores the character at a short scale (under 4 ft 9 in). The numbers above are at that stored scale, so they read small in absolute terms, but the proportions and ratios are scale-free.
- Bust: 51.3 inches
- Waist: 46.7 inches
- Hip: 64.4 inches
- Neck: 10.4 inches
- Hip to ankle length (rig distance, not a tape inseam): 20.8 inches

## Ratios

- Bust-waist ratio: 1.10 (bust divided by waist)
- Waist-hip ratio: 0.73 (waist divided by hip)

## Weight estimate

- About 260 pounds (118.0 kg). Density range gives 251-277 pounds (113.8-125.8 kg).
- Method: body volume measured from mesh cross-section slices, times a standard human body density range of 950 to 1050 kilograms per cubic metre (central value 985). Allow about plus or minus 20 percent on top of that for the mesh method itself, because stylised meshes, multi-layer body meshes, and arms in some slices all shift the volume. This is not a scale reading.
- Mesh volume used: 0.1198 cubic metres.

## Not measurable from this mesh

- thigh circumference: Mid-thigh slice did not give a clean per-leg loop in this mesh (leg groups are merged with the pelvis in this file). Not guessed.
- shoulder width: Shoulder bone heads in this file sit near the spine, so bone distance is not shoulder width, and the shoulder slice merges with the arms. Not guessed.

## How these numbers were measured, in plain language

- Bust: the widest cross-section around the chest, at the chest bone height, measured as a loop around the body mesh only, arms left out.
- Waist: the narrowest cross-section between the chest and the hips, found by checking slices across that whole band and taking the smallest clean loop.
- Hip: the widest cross-section around the hips and buttocks, found by checking slices across the hip band and taking the largest clean loop.
- Height: feet to top of head on the body mesh, in a standing rest pose.
- Hip to ankle length: hip bone height minus ankle bone height, from the model's own rig. This is a rig distance, not a fashion tape inseam (which starts at the crotch, below the hip bone), so it reads longer than a tape inseam.
- Research basis, summarised: standard body measurement points (bust at the fullest chest point, waist at the natural waistline, hip at the widest buttock point) as used in standard anthropometry guides; waist-hip ratio is waist divided by hip, with lower ratios generally in the commonly cited healthy range for women (around 0.85 or below in World Health Organization guidance) — that range is a general health reference for real people, not a target for a fictional model; body volume and density estimation follows the standard approach of volume times density, with human body density near that of water (about 985 kilograms per cubic metre on average, ranging roughly 950 to 1050 depending on body fat and muscle). Sources named, not copied at length: World Health Organization waist circumference and waist-hip ratio guidance, standard anthropometry measurement practice, and standard body density references.
