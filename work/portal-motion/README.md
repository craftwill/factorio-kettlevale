# Kettlevale portal loops

Each diorama combines the mod's own machine frames, recipe tints, ground, shadows, conveyor sprites and scenery. The tongs follow the items from the belt. The layout and timing illustrate each process in a short loop. The layouts use the game's artwork and custom timing.

Run these commands from the project root in a fresh Windows PowerShell session with FFmpeg and FFprobe available. The render script changes into the motion directory.

```powershell
.\work\portal-motion\Render.ps1 bakery 61
[SpriteLoop]::Run((Get-Location).Path,"cider",61)
[SpriteLoop]::Run((Get-Location).Path,"cake",61)
.\Encode.ps1
.\Finish.ps1
```

The renderer uses the packed art in `mod/kettlevale/graphics` and its matching offsets in `manifest.txt`. If you have regenerated `renders/pack.json`, the render script uses Node.js to refresh those offsets. The extra frame at time 4.8 seconds must be byte-identical to the initial frame. FFmpeg encodes frames 0 through 59, so the first frame never doubles at the join. The PNG posters retain the source resolution of 896 × 448. Each GIF is 720 × 360 with a fixed palette, 60 frames at 80 ms and no audio. Inspect the decoded `*-720-check.png` contact sheets. `Finish.ps1` saves validated posters and loops to `release/portal/motion`. To update the static site, copy the three GIFs into `release/gallery`.
