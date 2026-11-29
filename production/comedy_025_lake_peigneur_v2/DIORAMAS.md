# Lake Peigneur physical relief animations

Both models are original explanatory illustrations of the lake incident. Their horizontal extent, vertical depth and time are deliberately compressed. No measured mine plan or surveyed coast is implied.

The 4-second **cutaway.mp4** shows the shallow lake and a floating derrick above the salt galleries. Surface water converges toward a widening breach, flows down into the cut face, fills chambers and draws a barge toward the whirlpool. A section removes the intervening rock to make the flooded chambers visible.

The 4-second **reversal.mp4** places the lake on the left and the bay on the right. Delcambre Canal ordinarily carries lake water outward. White arrows disappear around 1.8 seconds. Amber arrows then point toward the lake and a greenish tint follows the inward saltwater current. The tint is a visual convention for brackish water.

Both files contain 120 unique frames at 30 fps, 720×1280; narration, captions and localized labels are added in the master cut. Blender 4.3.2, Cycles CPU, 20 samples, 1 render thread, no denoiser. Use the two scripts in one directory with Pillow, NumPy and ffmpeg available.
    
    blender -b -t 1 -P diorama_model.py
    python diorama_water.py cutaway reversal

The Blender script writes four lit plates and the exact camera projection. The compositor uses that projection and a deterministic, time-varying water mesh to generate the surface, descending column, flooding chambers, barge motion, wake, current reversal and salinity front.
