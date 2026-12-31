# Camera direction for new vertical episodes

Start with the action, then give the viewer a wider view of the space. Use the [auction example](../projects/empty-box/camera-sheet.jpg) for the change in scale between the audience, the hands opening the box and the stamp. Keep the key reaction, price and caption clear in a phone-sized preview.

In episode.json keep the prose camera direction and add a camera_move to each shot. Build the base eye, target, eyeEnd, targetEnd and vertical fov in technical.js. The renderer adds motion relative to that track. The same lens and viewpoint feed the reflections.

| camera_move | Use |
|---|---|
| push | Approach a face or an object as the stakes change |
| establish | Start high and wide, then glide into a room or crowd |
| crane | Rise and widen to show the layout and consequence |
| pullback | Reveal space beyond the subject at the end of a thought |
| orbit | Move around one focal point so near and far objects separate |
| detail | Stay close for small clues, hands and printed information |
| exact | Preserve the authored camera track for matched views and optical tests |

Go wide when the viewer needs to see the room, the distance between people, or the scale of the result. Keep the shot tight if the extra space would distract from a face or clue. Keep moving in the direction of the action. Avoid swinging the camera on every cut. Place enough real geometry beyond the shot edges for the wide pass. Use exact when the authored move is already strong. Without camera_move the authored trajectory stays unchanged. Never choose a move by shot number.

Inspect the first, middle and last frames of each move, then watch the narrated proof at phone size. Check for cut-off hands, hidden faces, unreadable labels, exposed set edges, motion through objects and sudden direction changes. Adjust the base camera or target before widening further. Preview before the full render.
