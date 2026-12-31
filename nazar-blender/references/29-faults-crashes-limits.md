# Chapter 29: faults, crashes, recovery, limits

Find the symptom, apply the fix, open the chapter for the rest. Check in this order: shape, then material, then light, then camera, then sampling.

## 1. Files, scripts, versions
| You see | Cause | Fix | Ch |
|---|---|---|---|
| Pink surfaces | image path broken | find missing files, relative paths | 01, 11 |
| Empty placeholders | library moved | Outliner > Relocate | 01 |
| Material gone after reopen | no users | fake user | 01 |
| `poll() failed` | operator needs another context | data call or `temp_override` | 02 |
| Exit 0, nothing made | no `--python-exit-code`, cancelled operator, disk | add the flag, check return, check file time | 02, 22 |
| Old values read back | not evaluated yet | `view_layer.update()` | 02 |
| Crash after adding items | dead reference | fetch again by name | 02 |
| `KeyError` node, socket or pass; `AttributeError` after upgrade | renamed | find by type; one version helper | 02, 30 |
| Look changed, no error | changed default | set every value you rely on | 30 |
| Queue runs nothing | stale lock of a dead process | check the process lives | 22 |

## 2. Shape and scale
| You see | Cause | Fix | Ch |
|---|---|---|---|
| Black specks, flicker where parts meet | shared plane | step or join | 04 |
| Flat stripes, stepped outline, facets | too few segments, smooth angle | more facets; re-tessellate CAD | 04, 08 |
| Cloudy grey near a bevel | averaged normals | Harden or Weighted Normal | 04 |
| Boolean fails or cuts only sometimes | open mesh, coplanar walls | close it, Exact, lengthen cutter | 04 |
| Bevel thinner than set | clamp overlap, tiny edges | dissolve, then bevel | 04 |
| Molten edges | radius over half the thickness | smaller radius per part | 12 |
| 1000 or 25.4 times off; lies on its back | unit, up axis | scale once and apply; set axes | 08 |
| Letters filled, spiky, unevenly spaced | overlaps, wide bevel, kerning | unite, smaller bevel, pair values | 05 |
| Brush stretched; remesh loses UVs | unapplied scale; voxel remesh | apply; remesh before UVs | 07 |
| Geometry nodes: nothing changes; copies jump | wrong domain; random by index | check Spreadsheet; random by `id` | 06 |
| Gears miss, lid cuts wall, pile-like exploded view | centres, hinge axis, mixed directions | formulas; sweep states; one axis | 09 |
| Joint pinches; part slides off hinge | linear blend; pivot | Preserve Volume; move pivot | 24 |
| Sim passes through, explodes, stays stale | substeps, starts intersecting, old cache | raise, separate, delete bake | 25 |

## 3. Maps and materials
| You see | Cause | Fix | Ch |
|---|---|---|---|
| Bake: black patches, neighbour ghost | ray distance | raise or lower extrusion | 10 |
| Seams at distance | margin small | larger margin | 10 |
| Data map washed or dark; grooves as ridges | colour space; sign or green | Non-Color; flip | 10, 14 |
| Stair steps in relief | 8-bit height, coarse dicing | 16-bit, cubic, finer | 10, 14 |
| Displacement only shades | method Bump Only | set displacement | 11 |
| Shimmer in motion | detail under a pixel | coarser, or roughness | 11 |
| Plastic metal or leather | one even roughness, typed colour | true values, roughness map | 11, 14 |
| Flat outline on knurl or weave | bump only | geometry | 14 |
| Grey clay metal; white plastic metal | one even patch; bright all round | graded card; dark strips | 12 |
| Black dirty metal face | mirrors empty world | card at the mirror angle | 12 |
| Edge lost on white | nothing dark beside it | dark card | 12, 13 |
| Waxy or glowing part; black patches | scatter radius; open mesh | radius from mm; close | 15 |

## 4. Glass, stones, light
| You see | Cause | Fix | Ch |
|---|---|---|---|
| Black patches in stones | bounces used up | glossy 12, total 16 | 13 |
| Parts black under a clear cover | lamp not linked to cover; cover blocks rays | list the cover; hide from shadow, glossy, transmission | 13, 16 |
| Pale ring round a drink; stripes at the wall | gap or two faces | overlap or one face | 13 |
| Whole scene lit by a "linked" lamp | empty receiver collection | give it a member | 16 |
| Group pass black; groups do not add up | dot in name, no member; ungrouped light | rename; group all; compare noisy | 16, 19 |
| Stale light group | persistent data | off, render again | 16 |
| Product floats | shade missing or only soft | contact line plus soft shade | 16, 18 |

## 5. Camera and photo match
| You see | Cause | Fix | Ch |
|---|---|---|---|
| No blur, or all blur | f-stop not converted for units | factor = metres per unit | 17 |
| Leaning verticals; framing jumps with size | tilt; sensor fit Auto | level + shift; fix axis | 17 |
| Sticker look in a photo | edges, blacks, grain | match softness, zones, grain | 18 |
| Toy look | mirrors a studio, wrong scale | plate environment; known size | 18 |
| Masks or labels off under glass | refraction | move the map per depth | 18, 21 |

## 6. Noise, colour, output, film
| You see | Cause | Fix | Ch |
|---|---|---|---|
| Single white dots | small lamp via mirror bounce | bigger lamp, clamp indirect | 19 |
| Speckle stays with more samples | detail or reflections, not noise | two seeds; fix bump or light | 19 |
| Sparkle weaker than expected | indirect clamp 10 default | raise or 0 | 19 |
| Smeared grain | denoiser without albedo and normal | add passes, more samples | 19 |
| Out of memory; "Error writing tile" | passes, temp disk | test at final size; fewer groups; free disk | 19 |
| Dots after rebalancing | noisy layer gained | gain up to 3, else re-render | 19, 21 |
| Brand colour shifted; white grey | view transform | chapter 21 table | 21 |
| Fringe on cut-out; jagged mask | premultiply; index pass | composite premultiplied; Cryptomatte | 21 |
| Banding | 8-bit | 16-bit master, dither or grain | 21 |
| EEVEE: reflections or glass wrong | screen-space limits | probes, overscan, or Cycles | 20 |
| Pulsing spin; loop hitch; gear backwards | easing; doubled frame; aliasing | linear; drop last; slow it | 23 |
| Film dark or colours shifted after encode | view applied twice; 601/709 | Standard; tag matrix | 26 |
| Film unplayable after crash | rendered straight to video | frames first | 26 |

## 7. Recovering files [S16]
| Situation | Do |
|---|---|
| Closed without saving, normal quit | File > Recover > Last Session (`quit.blend` in the temp folder) |
| Crash or power cut | File > Recover > Auto Save, pick by time, then Save As at once |
| Saved over good work | open the `.blend1` beside the file (Save Versions) |
| Nothing there | temp files can be deleted by a restart or disk cleanup; rebuild from the script (02) |

- Auto save runs every 2 minutes by default. It does **not** hold changes made inside Edit, Sculpt or Texture Paint mode (chapter 01): leave the mode or save by hand.
- Undo is not recovery. Never save over a file that warns it is from a newer version.

## 8. Crashes [S17]
| Step | Do |
|---|---|
| Common causes | out of memory, graphics driver or hardware, a Blender bug |
| Read the log | Windows: `<file name>.crash.txt`; Linux: `blender.crash.txt` in `/tmp`; macOS: Crash Reporter or `~/Library/Logs/DiagnosticReports/` |
| Isolate | run from the command line with `--factory-startup --debug-all`; then add your add-ons back one at a time (nt) |
| Reduce | fewer undo steps, fewer passes, smaller textures, update drivers |
| Report | attach the crash file and the smallest file that fails |

## 9. Known limits
| Limit | Ch |
|---|---|
| 4.5 has no dispersion | 13 |
| Small objects are unstable in rigid physics: simulate a 10x copy (factor unsourced) | 03 |
| Positions reliable to about 5,000 units; data names 63 bytes | 01 |
| Re-baked simulations may differ: keep the cache | 25 |

## Sources
- [S16] Blender Manual 4.5 source, recover.rst (CC BY-SA), https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/troubleshooting/recover.rst
- [S17] Blender Manual 4.5 source, crash.rst (CC BY-SA), https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/troubleshooting/crash.rst

