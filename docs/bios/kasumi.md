# Kasumi — measurements from the model itself

Plain note: this character is fictional. These numbers are measured from the 3D model's own geometry, for simulation realism in Physique Lab. They are not real-person medical data, and the weight is an estimate from mesh volume, not a weighed scale reading.

Measured from: `/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend`
Note: this file stores the mesh at only 0.314 metres as imported, about 1/37 of a normal adult height, so its scale factor is missing or wrong. No measurement from this file is used as-is; a re-measure from the original file at correct scale is owed.
Note: the body mesh list for this run also included small accessory meshes (Bunny_Suit_1, Bunny_Suit_2, Bunny_Suit_3, Bunny_Suit_4, Bunny_Suit_5, School_Panties, Swimsuit_1, Swimsuit_2, Swimsuit_3, Swimsuit_4, Swimsuit_5, Swimsuit_6, Swimsuit_7, Swimsuit_Fortune). They may add a small amount to bust/hip, so treat those two numbers as upper estimates.
Scale note: Raw height 31.43 units in cm range, treated as cm.
Body mesh used: Body, Bunny_Suit_1, Bunny_Suit_2, Bunny_Suit_3, Bunny_Suit_4, Bunny_Suit_5, Collar_1, Collar_2, Collar_3, Collar_4, Glasses_1, Glasses_2, School_Panties, School_Ribbon, Swimsuit_1, Swimsuit_2, Swimsuit_3, Swimsuit_4, Swimsuit_5, Swimsuit_6, Swimsuit_7, Swimsuit_Fortune, Сostume_Classic_1_0, Сostume_Classic_1_1, Сostume_Classic_1_2, Сostume_Classic_1_3, Сostume_Classic_1_4, Сostume_Classic_1_5, Сostume_Classic_1_7, Сostume_Classic_2_1, Сostume_Classic_2_2, Сostume_Classic_2_3, Сostume_Classic_2_4, Сostume_Classic_2_5, Сostume_Classic_2_5.001, Сostume_Classic_2_8

## Measurements (American units first)

- Height: not measurable from this mesh (see below)

## Ratios

- No ratio could be worked out honestly from the measurements above.

## Weight estimate

- Weight estimate: not measurable from this mesh (see below).

## Not measurable from this mesh

- height: File height 0.31 m is outside the 1.2-2.2 m adult range, so the file scale or pose is not a clean standing scale. Raw bounding height is reported, not used as a standing height. Next step: check the file scale and rest pose, then re-measure.
- bust circumference: Bust slice did not give a clean torso-only loop in this mesh (arms, clothing, or a multi-layer body mesh got in the way). Not guessed.
- waist circumference: Waist slice did not give a clean torso-only loop, or the waist value was larger than bust/hip by more than expected, which points to a wrong landmark. Not guessed.
- hip circumference: Hip slice did not give a clean torso-only loop in this mesh. Not guessed.
- neck circumference: Neck slice did not give a clean loop in this mesh. Not guessed.
- thigh circumference: Mid-thigh slice did not give a clean per-leg loop in this mesh (leg groups are merged with the pelvis in this file). Not guessed.
- shoulder width: Shoulder bone heads in this file sit near the spine, so bone distance is not shoulder width, and the shoulder slice merges with the arms. Not guessed.
- inseam: Hip-to-ankle bone distance was outside the plausible range or the ankle bone was not found. Not guessed.
- weight estimate: Height scale in this file is not reliable (outside 1.2-2.2 m), so volume and weight from that same scale would not be honest either. Weight is owed after the scale/pose is fixed and the file is re-measured.

## How these numbers were measured, in plain language

- Bust: the widest cross-section around the chest, at the chest bone height, measured as a loop around the body mesh only, arms left out.
- Waist: the narrowest cross-section between the chest and the hips, found by checking slices across that whole band and taking the smallest clean loop.
- Hip: the widest cross-section around the hips and buttocks, found by checking slices across the hip band and taking the largest clean loop.
- Height: feet to top of head on the body mesh, in a standing rest pose.
- Hip to ankle length: hip bone height minus ankle bone height, from the model's own rig. This is a rig distance, not a fashion tape inseam (which starts at the crotch, below the hip bone), so it reads longer than a tape inseam.
- Research basis, summarised: standard body measurement points (bust at the fullest chest point, waist at the natural waistline, hip at the widest buttock point) as used in standard anthropometry guides; waist-hip ratio is waist divided by hip, with lower ratios generally in the commonly cited healthy range for women (around 0.85 or below in World Health Organization guidance) — that range is a general health reference for real people, not a target for a fictional model; body volume and density estimation follows the standard approach of volume times density, with human body density near that of water (about 985 kilograms per cubic metre on average, ranging roughly 950 to 1050 depending on body fat and muscle). Sources named, not copied at length: World Health Organization waist circumference and waist-hip ratio guidance, standard anthropometry measurement practice, and standard body density references.
