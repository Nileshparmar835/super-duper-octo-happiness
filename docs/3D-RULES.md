# 3D rules (learned building the auction, island and crooked-wall episodes)

## Length
- A Short may be **any length up to 60 seconds**. Let the story decide. Never pad to reach a minute, never rush to fit a shorter target.

## Geometry and materials
- Bevel box edges so trim catches light. Build sets with near, middle and far layers.
- Give every surface a material (roughness, metal, emission) and a pattern: marble, wood, cardboard, velvet, carpet, gold, plaster, paper, stone, water, sky.
- Only characters are flat cards (turned to face the camera). Props, particles and effects are 3D.

## Light and image
- One shadowed key light, sky/ground ambient, up to 10 point or spot lights, contact shadows under feet.
- Post: depth ambient occlusion, ink edges, bloom, filmic tone curve, grade, depth of field, vignette. Faces bypass the grade.
- Set exposure per environment. Snow and white paper need about 0.46-0.6.
- Floors that should shine get a planar reflection. Water needs moving normals and shoreline foam that follows the water level.
- Powder, dust and mist are soft additive puffs that solid objects can hide.
- Clamp dot products before `pow`; one NaN spreads into a black patch through bloom.

## Camera (9:16)
- Visible width at distance d is 1.125 * d * tan(vertical_fov / 2). Check it before placing two characters.
- Keep faces above the caption line (69.7% of frame height).
- 25-32 shots, each showing something new. Arc about +/-8 degrees per shot for parallax, mix push-ins with pull-backs, ease in with a short whip.
- The first frame shows the hook with nothing clipped.

## Characters
- Talking lines flap the mouth; idle faces blink; walking bobs.
- Clear `out/cast/` after editing a cast file, or old drawings are reused.

## Voice and sound
- Keep Ryan. Generate several takes; compare pitch and pace with the approved recording; check the words by alignment; trim noise before the first word.
- Duck music and effects under narration; master to -14 LUFS.

## Before delivery
- View a still of every shot, then one frame per second of the proof.
- `python tools/study/qa_motion.py proof.mp4` must print PASS.
- Wait for approval before the final render. Deliverables: preview sheet and MP4 (720p unless asked otherwise).
