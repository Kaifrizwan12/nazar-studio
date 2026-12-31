# 12 Metal
See also 04, 11, 16, 21. Sources at the end.

## 1 What it is for
Any surface where light bounces off bare metal: cans, taps, cutlery, phones, tools, jewellery, foil. Paint, powder coat, rust and thick lacquer are NOT metal to the renderer, even on a metal part (Metallic 0) [S19].

## 2 How it works
- Polished metal has no look of its own. It shows the room, coloured by the metal. So the picture is made by what the face mirrors, then by the material [S43, S47].
- Three signs make people say "metal": sheen over most of the surface [S15]; many bright areas; and, if all is bright, local dark-to-light contrast [S16].
- A flat face sees a patch of a few degrees; a round one sees nearly the whole room. That is why one rig cannot serve both (M05, M10).
- Roughness spreads the mirror image; brushing spreads it across the grain only [S18, S59].

**Which light for which face**
| Face | Give it | Avoid |
|---|---|---|
| Curved, bumpy, embossed; smooth | light all round that runs from bright to dark, plus one or two dark strips. Rated 90 of 100 "metal" | two lamps in a black world: 37, reads as black gloss [S15]; evenly white all round: reads as white plastic [S16] |
| Plain flat mirror | one graded card that fills its patch, or its own small lamp, or turn or dome the face slightly | a large even box: one flat tone (tested) |
| Tube, can, tumbler | long strip with a run to one side, dark card outside the picture each side [S41, S46] | white tent alone: "a flat gray tube" [S46] |
| Satin, blasted, brushed | one or two defined lamps [S15]; lamp angle shows the grain | relying on light from everywhere: metal rating falls with roughness [S15] |
| Black or dark metal | a bright strip along each edge, on its own lamp | lowering the whole picture |

## 3 Steps
**By hand**
1. True size in metres, edges rounded (table 4b), normals clean.
2. Material: values from 4a. Roughness and Anisotropic from 4c. No texture yet.
3. Camera locked. For every visible face ask what it mirrors: reflect the view ray, or put a small bright ball where you think the patch is and look.
4. Put the card there. Flat face: card width = face x (camera distance + card distance) / camera distance. Round: a card from A to B degrees shows from R sin(A/2) to R sin(B/2).
5. Put the run ON the card: Emission with a Gradient Texture and Color Ramp from bright to nearly dark, dark end at the edge you want to define. No diffuser simulation is needed.
6. Fill the space behind the camera, or black will show in every face-on part (M12).
7. White page: dark cards just outside the picture. Dark page: bright strips.
8. Only now grain, wear, colour film. Check at final pixel size.
9. Measure 5, 50 and 95 % per face beside a photograph of the same shape and finish.

**By script** (own patterns, 4.5 names checked against the source and docs.blender.org/api/4.5; run in 4.5.10)
```python
import bpy
from math import sqrt

def metal(name, base, edge, rough, aniso=0.0, grain=None):
    """grain: None, 'SUNRAY', 'CIRCULAR' (round Z) or a UV map name."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.distribution = 'MULTI_GGX'
    v = p.inputs
    v['Base Color'].default_value = (*base, 1)
    v['Specular Tint'].default_value = (*(min(e, 1) for e in edge), 1)
    v['Metallic'].default_value = 1
    v['Roughness'].default_value = rough
    v['Anisotropic'].default_value = aniso
    if grain:
        t = nt.nodes.new('ShaderNodeTangent')
        if grain in ('SUNRAY', 'CIRCULAR'):
            t.direction_type, t.axis = 'RADIAL', 'Z'
            v['Anisotropic Rotation'].default_value = 0.25 if grain == 'CIRCULAR' else 0.0
        else:
            t.direction_type, t.uv_map = 'UV_MAP', grain   # map U must run ACROSS the grain
        nt.links.new(t.outputs[0], v['Tangent'])
    return m

def from_alpha(ax, ay):            # measured widths to Blender inputs
    lo, hi = sorted((ax, ay))
    return sqrt(sqrt(ax * ay)), min((1 - lo / hi) / 0.9, 1.0)

def base_and_edge(n, k):           # one colour channel, linear
    def F(c):
        a = n*n + k*k
        return .5*((a*c*c-2*n*c+1)/(a*c*c+2*n*c+1) + (a-2*n*c+c*c)/(a+2*n*c+c*c))
    f0 = F(1); return f0, F(1/7) / (f0 + (1-f0)*(6/7)**5)

def card_width(face, cam, card): return face * (cam + card) / cam
```
Known answers: `from_alpha(.04, .135)` = 0.271, 0.782. `base_and_edge(1.333, 7.434)` = 0.912, 0.886. `card_width(40, 500, 150)` = 52.
Radial tangent works only round the axis that stands on the face: with an axis lying in the face the metal turns nearly black (tested); use a UV map there. It uses the object's bounding box centre [S06]: keep discs centred and square in X and Y, or use a UV map.

## 4 Settings
**4a Colour, linear sRGB** (Base Color / Specular Tint) [S18, S19]
| Metal | Base | Edge |
|---|---|---|
| Steel | .669 .639 .598 | .789 .823 .870 |
| Chrome | .654 .685 .701 | .688 .728 .798 |
| Aluminium | .916 .923 .924 | .910 .936 .959 |
| Silver | .991 .985 .974 | .994 .995 .998 |
| Platinum | .765 .730 .676 | .793 .815 .840 |
| Gold | 1.0 .773 .307 | .971 1.0 .994 |
| Copper | .932 .623 .522 | .982 .947 .945 |
| Brass | .910 .778 .423 | .952 .979 1.0 |
| Titanium | .441 .400 .361 (Blender: .617 .576 .540) | .865 .906 .946 |

Real alloys vary: gold and titanium especially; match a photograph under known light. Physical Conductor in the Metallic BSDF takes n and k directly. The Blender manual's edge tints are too dark (M15).

**4b Edges**
| Process | Radius | Source |
|---|---|---|
| Tumbled small part | 0.08 to 0.13 mm | S30 |
| Drawing note "break edges" | 0.2 to 0.5 mm | S32 |
| Limit | real fillet at most half the thinnest wall, a quarter to keep faces flat; Bevel node typed value at most a quarter | M21 |
| In the picture | bright line = radius x half the lamp's angle: a 17 deg lamp needs a radius of 7 px for the full line, 2 px give a third; a 90 deg lamp 1.3 px | tested |

Bevel node: it looks like a real round of 0.4 of the typed radius, so type 2.5 times the real one, then check the thin wall (measured: typed 1/8 of the thickness leaves 87 % flat, 1/4 68 %, 1/2 32 %, all of it 3 %). Samples 4; cost about 20 % [S02], 41 % where it fills the picture; its bright line has 40 % of a real edge's brightness at 1 px, 23 % at 10 px (tested).

**4c Finish**
| Finish | Real height | Start with | Notes |
|---|---|---|---|
| Mirror polish | Ra 0.02 to 0.10 µm [S29] | Roughness 0.02 to 0.08 | [unsourced start]; the light run does the work |
| Hairline | 0.14 to 0.20 [S29] | 0.20 to 0.27, Anisotropic 0.8 | [unsourced start] |
| Brushed (about grit 240) | 0.38 [S28] | 0.27, Anisotropic 0.78 | measured aluminium [S22] |
| Stronger show brushing | | Anisotropic 1.0 | ratio 10 to 1, the most Cycles allows [S06, S59] |
| Sunray | as brushed | tangent Radial, Rotation 0 | two or more bright fans |
| Circular, turned | as brushed | tangent Radial, Rotation 0.25 | pot bases, lids |
| Bead blasted | 0.81 RMS, one sample [S23] | 0.45 to 0.6, no Anisotropic | [unsourced start] |
| Cast | die 0.8 to 3.2, investment 1.6 to 6.3, sand 12.5 to 50 [S33] | 0.4 to 0.7 plus real relief | sand cast: displacement, soft edges |
| Stamped, pressed | sheet finish stays | sheet value, stretched grain at bends | radii soft outside, burr on one side (H7) |

**4d Layers**
| Case | Build |
|---|---|
| Dyed anodised aluminium | Metallic 1, dye colour in Base Color, Roughness about 0.3 [S19]; oxide 1.8 to 25 µm, clear and dyeable [S34]. Blast first for the soft phone look |
| Heat-blued steel, coloured titanium | 5.0 and newer: Thin Film on metal, for titanium IOR 2.488, 20 to 300 nm [S12, S19]. 4.5: ignored on metal [S03]; colour by ramp |
| Chrome plate | chrome values; polish of the part underneath decides; skin 0.25 to 0.5 µm [S61] |
| Clear lacquer on metal | Coat Weight 1, Coat IOR 1.5, own Coat Normal for its ripple [S03] |
| Paint, powder coat | Metallic 0; powder needs over 50 µm to lie smooth, below that orange peel [S36]; fill edges rounder than bare metal |
| Black hard coat (DLC) | hunch H4: Metallic 0, dark base, IOR 2.4 |
| Foil | aluminium values; one side shiny, one dull [S35]; sharp creases, no bevel; many small facets give the contrast for free |
| Rust | Metallic 0, Roughness 1, base .181 .057 .017 [S19]; hard mask to bare metal, raised by displacement |
| Wear | bare metal at edges and touch points only, by mask; prints go into Roughness, not colour. No study gives a dose; keep clean product pictures clean |

## 5 Rules
**Tested in Blender 4.5.10:** M01, M04, M05, M07, M08, M09, M10, M11, M12, M14, M15, M16, M17, M18, M19, M20, M21, M22, M23. Not tested: M02 (the ratings, from the paper); M03 (which satin light people prefer); M06 (bright to dark run looks better); M13 (colour table); M24 (anodised, rust and paint settings); M25 (tones of museum silver).

All: our research notes (not in the kit) M01 to M25. Five decide most pictures: M01 find the patch; M04 light all round but changing; M09 dark beside chrome on white; M17 lines under 2 px are roughness; M21 radius at most half the wall (Bevel node: a quarter).

**Pixel rule for grain.** Lines per mm x 2 = the px per mm needed before lines exist. 26 lines per mm: 52 px per mm. A 1600 px picture 60 mm wide has 27 (tone); at 3500 px it has 58 (lines). Decide at final size; use Roughness plus a faint irregular Bump, and fade the Bump out by hand below the limit. Tested: ribs 2 px wide are an even tone, 3 px still show fully, 1.5 px make moire; Bump looks like real relief from 4 px a rib. Lost relief turns into roughness: alpha² + 2 x slope² [S25].

## 6 Lessons from real work
| Went wrong | Evidence | Fixed by |
|---|---|---|
| Metal passed the numbers, looked like clay | one grey over a whole face, seen on several parts | run inside each face; graded card (M06) |
| "Raking light" did nothing on polished grooves | before and after pictures | card in the mirror direction |
| Thin teeth looked melted | Bevel radius above wall thickness | M21 |
| Brushing became drawn scratches | same scene at 1600 and 3500 px | pixel rule |
| More grain added to a dull part made it look fake | two versions side by side | smooth metal, better reflector: "looks drawn" is mostly a light fault |
| Soft boxes on all sides made a mechanism look like CAD | several rounds | one strip, little fill. Flat machined faces: do not copy this to curved polish |
| Polished parts under clear glass went black | level 16 to 20 of 255, 253 without the glass | glass in the lamp's light set, or hidden from glossy and shadow rays; see chapter 13 |
| Gold mirrored in steel looked like a stain | crop at 100 % | block that reflection on the face, keep the gold |

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| Black or dirty face | mirrors empty world, often behind the camera | card there; M11, M12 |
| Grey clay | one even patch; or Metallic between 0 and 1 | graded card; Metallic 0 or 1 |
| White plastic | bright everywhere | add dark strips |
| Chrome toy | mirror polish everywhere, hard white shapes, sharp edges | mix finishes, soften card ends, round edges |
| Edge lost on white | nothing dark beside it | dark card outside the picture |
| Edge has no light line | radius under 1 px, or its 90 degree sweep mirrors only dark | larger radius; a small strip |
| Molten look | radius too large | M21 |
| Fans of a disc wrong or lopsided | Rotation off by 0.25; disc not centred in its box | table 4c; UV map |
| Sparkle, noise in brushing | unresolved Bump | pixel rule; more samples; never cure by denoiser alone |
| Dashes on a hairline edge | separate lamps mirrored in a perfect mirror | Roughness about 0.25 on that edge |
| Rough metal too dark | single-bounce GGX loses 1 % at roughness 0.3, 19 % at 0.6, 67 % at 1 (tested) | Multiscatter GGX [S01] |
| Lamp moved, highlight as bright as before | normal: distance changes size only | change lamp strength or card gradient |

**Three products.** *Drinks can:* aluminium, Roughness 0.15 to 0.25 under clear or coloured lacquer, one long strip with a run, dark cards each side, seam and rim with real radii. *Chrome tap on white:* chrome values, varying light all round, dark strips on both sides, white behind the camera. *Phone frame:* anodised aluminium, Roughness 0.3 to 0.45, defined strip along the edge, polished chamfer as a separate material with its own patch. [Roughness values unsourced starts.]

## 8 Engines, versions, open points
- our research notes (not in the kit): n and k to colour (TAKE, BSD-3), metals table (TAKE, CC0), spectral files (TAKE, Apache-2.0), finish to roughness, Bevel gate, card finder, tone check.
- Versions: Metallic BSDF exists from 4.3; pages identical in 4.5, 5.0, 5.2 [S01]. 4.5: Bump has Filter Width, default 0.1 px [S11]. 5.0: thin film on metals [S12]. 5.2 LTS is the newest with notes; nothing new for metal in 5.1 and 5.2 [S14]. Bevel code the same in 4.5 and 5.0 [S04].
- Strong anisotropy: energy correction "might not be perfect" [S13]. Models are too rough for most real metals against photographs [S23]: go lower when a render looks veiled.
- Open: gaps.md, hunches.md. Not tested: which light people rate as most metallic (needs viewers).

## Sources
- [S01] Blender manual, Metallic BSDF, 4.5 (same text in 5.0 and 5.2) https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/metallic.html
- [S02] Blender manual 4.5, Bevel Node https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/bevel.html
- [S03] Blender manual 4.5, Principled BSDF https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html
- [S04] Cycles 4.5.0 https://github.com/blender/blender/blob/v4.5.0/intern/cycles/kernel/svm/bevel.h (unchanged in v5.0.0 by diff)
- [S06] Cycles 4.5.0 https://github.com/blender/blender/blob/v4.5.0/intern/cycles/kernel/svm/closure.h , https://github.com/blender/blender/blob/v4.5.0/intern/cycles/kernel/svm/tex_coord.h (`svm_node_tangent`)
- [S11] Release notes 4.5 Cycles, https://developer.blender.org/docs/release_notes/4.5/cycles/
- [S12] Release notes 5.0 Cycles https://developer.blender.org/docs/release_notes/5.0/cycles/
- [S13] Release notes 4.0 Cycles https://developer.blender.org/docs/release_notes/4.0/cycles/
- [S14] Release notes 5.1 and 5.2 LTS Cycles https://developer.blender.org/docs/release_notes/5.1/cycles/ , https://developer.blender.org/docs/release_notes/5.2/cycles/ (5.3 page listed as in work)
- [S15] Todd, Norman, The visual perception of metal, Journal of Vision 18(3):9, 2018, https://doi.org/10.1167/18.3.9
- [S16] Norman, Todd, Phillips, Effects of illumination on the categorization of shiny materials, JOV 20(5):2, 2020, https://pmc.ncbi.nlm.nih.gov/articles/PMC7409589
- [S18] Portsmouth, Kutz, Hill, OpenPBR: Novel Features and Implementation Details, https://arxiv.org/abs/2512.23696 (v2), sections 2.2, 3.2, appendix D
- [S19] Physically Based database, https://github.com/AntonPalmqvist/physically-based-api, release 2026-10-26
- [S22] Ngan, Durand, Matusik, Experimental Analysis of BRDF Models, 2005, https://people.csail.mit.edu/addy/research/ngan05_brdf_eval.pdf
- [S23] Avolio, d'Eon, Steinberg, On the Accuracy of Surface Scattering Theories, Eurographics short papers 2026, https://diglib.eg.org/bitstream/handle/10.2312/egs20261011/egs20261011.pdf
- [S25] Tokuyoshi, Kaplanyan, Stable Geometric Specular Antialiasing, JCGT 10(2), 2021, https://jcgt.org/published/0010/02/02/
- [S28] Euro Inox / ISER, Roughness measurements of stainless steel surfaces, https://www.edelstahl-rostfrei.de/fileadmin/user_upload/ISER/downloads/RoughnessMeasurement_EN.pdf
- [S29] IMOA, Mechanical finishes, https://www.imoa.info/molybdenum-uses/molybdenum-grade-stainless-steels/architecture/mechanical-finishes.php
- [S33] University of Arkansas, Mechanical design, casting tolerances https://uark.pressbooks.pub/mechanicaldesign/chapter/types-of-casting-process-and-excepted-tolerances/
- [S34] Aluminum Anodizers Council, Reference guide, https://www.anodizing.org/anodizing-reference-guide/
- [S35] Wikipedia, Aluminium foil https://en.wikipedia.org/wiki/Aluminium_foil
- [S36] Wikipedia, Powder coating https://en.wikipedia.org/wiki/Powder_coating
- [S41] Joe Lenton, How to Create Gradients of Light, PetaPixel, Aug 2023 https://petapixel.com/how-to-create-gradients-of-light-product-photography/
- [S43] Alex Cooke on Karl Taylor, chrome golf clubs, Fstoppers, 12 Oct 2026 https://fstoppers.com/education/lighting-chrome-golf-clubs-harder-it-looks-905024
- [S46] Evolve, Photographing glass and reflective products, 14 Dec 2026 https://evolveamz.com/photographing-glass-reflective-products/
- [S47] Studiography, Family of Angles, 2010 https://studiography.blogspot.com/2010/09/family-of-angles.html
- [S59] KeyShot, How to Render Brushed Metals, 27 Jul 2016 https://www.keyshot.com/blog/how-to-render-brushed-metals-in-keyshot/
- [S61] IEEE Technology Navigator, Chrome plating https://technav.ieee.org/topic/chrome-plating

