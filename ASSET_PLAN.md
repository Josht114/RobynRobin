# Robyn Robin — Asset Plan

What every level is made of today, what the free packs already cover in the **New look**, and the custom models still to make in Blender.

## How to read this

Every level is built in code from boxes, cylinders and balls. The New look ([Look.cs](Assets/Scripts/Look.cs)) dresses those shapes without changing how anything plays. Each custom model falls into one of three kinds, and the kind decides how it must be built:

| Kind | What it is | Rule for the model | How it goes in |
|---|---|---|---|
| **Gameplay** | Anything you stand on, climb, bounce off or ride | Must fill **exactly** the same box as the shape it replaces: same size, flat where you land. The old invisible shape stays as the collider. | `Props.FillBox` over the old shape, then the old renderer is hidden |
| **Character** | Enemies and moving things (yeti, ghosts, crab, robots) | Keep moving parts (arms, legs, lids) as **separate meshes** so the existing code can keep wobbling them. Size close to today's shape. | Swapped onto the existing moving object |
| **Dressing** | Things just to look at | Any shape. Size is a target height. | `Scenery` list in [Scenery.cs](Assets/Scripts/Levels/Scenery.cs) |

**Priority:** ★★★ = big visible win, ★★ = nice, ★ = polish.

**Scale:** the robin is **0.9 m** tall. Indoor levels are "tiny robin in a giant house", so furniture is about **5× real size** (a kitchen table top sits 4.4 m up).

**Already in the New look, all levels:** ambientCG textures (grass, wood floor, tiles, carpet, plaster, planks, snow, moon dust), recorded sound effects and a music track per place.

---

## Where things stand

**All 16 levels and the hub have been reworked in the Garden's style and checked in the game (22 December 2026).** The tables below are the original wish list, kept for sizes and rules. The Classic look and the original Kenney models are still there.

| What | Made by | Lives in |
|---|---|---|
| Each level's own models, posters, signs and screens | `level_models.py` (with `level_kit.py`, `level_parts.py`, `level_parts2.py`, `level_table.py`) | `Models/Custom/<level>/` and its `dress.txt` |
| Replacements for the 163 borrowed Kenney models | `level_props.py` (with `props_nature.py`, `props_things.py`) | `Models/Custom/Props/` (used first; the Kenney original is the fallback) |
| Robin, polar bear, hats, enemies, sweets, balloon, cannon, nest | `level_people.py` (with `people.py`) | `Models/Custom/shared/` and its `dress.txt` |
| Textures and materials | `garden_textures.py`, `level_textures.py` | `Textures/Garden/`, `Materials/Garden/materials.txt` |

In Unity, [CustomDress.cs](Assets/Scripts/Levels/CustomDress.cs) puts the models on using the `dress.txt` lists, and [PlainDress.cs](Assets/Scripts/Levels/PlainDress.cs) gives every shape that is still plain rounded edges and a texture in its own colour. Solid shapes are unchanged, except that the replacement trees added as scenery are now solid only at the trunk.

---

## Shared across every level

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| Wrapped sweet (3 colours) | Gameplay (pickup) | 0.45 m | Twisted-wrapper sweet. It has to keep its glow, so the model gets the glow material. The trigger collider stays. | ★★★ |
| Golden sweet | Gameplay (pickup) | 0.55 m | A bigger, star-shaped wrapper, gold | ★★★ |
| Nest | Gameplay | 2.6 m across | A woven twig ring with straw, holding the three blue eggs. The flat inside floor must match the current disc. | ★★★ |
| Nest beacon | Dressing | — | Keep it as an effect, no model needed | — |
| Balloon | Gameplay (lift) | 1.2 m | Proper balloon with a knot and a curly string. Pops, so a single mesh is fine. | ★★ |
| Bubble wand | Gameplay | 1.5 m | Wand with a dripping soap ring | ★ |
| Party cannon | Gameplay | 2.5 m | Toy cannon on wheels with a loading funnel. It must leave the loader's trigger space clear. | ★★ |
| Bouncy mushroom / bouncer | Gameplay | varies | Spotty mushroom cap: the top must be a flat-ish dome matching the bounce disc | ★★ |
| Butterfly | Dressing | 0.3 m | Two wing meshes, so the code can flap them | ★ |
| **Robin** (player) | Character | 0.9 m | Your own character. A proper low-poly robin with separate wings, tail and legs, and slots for every outfit (top hat, crown...). | ★★★ |
| **Polar bear** (player 2) | Character | 1.0 m | Same treatment: separate arms and legs, with outfit slots | ★★★ |

---

## Robin's Meadow (hub)

A round lawn with a door to every level, a fountain and the wardrobe corner.

**Already covered (New look):** grass texture, Kenney flowers, mushrooms and grass tufts, bunnies and chicks, recorded music.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| Level door frame | Gameplay | about 3 × 4 m | A storybook door frame with a little sign showing the level's picture. One model, tinted by the level's colour. The doorway trigger stays. | ★★★ |
| Fountain | Gameplay | 4 m across, 2 m tall | Stone fountain with a bowl you can stand on (the cannon lands you on top) | ★★ |
| Wardrobe | Gameplay | 3 × 3.6 × 1.2 m | Painted wardrobe with a mirror on the door | ★★ |
| Mushroom stools | Gameplay | about 2.5 m across | Red-and-white toadstools, flat on top | ★★ |
| Hedge ring segments | Gameplay | 4.2 × 2.4 × 1.6 m | Clipped hedge block with leafy edges | ★ |
| Signpost "Robin's Meadow" | Dressing | 2.5 m | Wooden arrow signs | ★ |

---

## The Garden

Flower pots, a pond, a shed, bouncy mushrooms, a hose, and the Old Oak with the nest.

**Reworked and checked in the game:** every model below, plus the trees, bushes, flowers, grass, toadstools, rocks, stump, log, signpost, planter, bunny, cat, dog, gnome, bird house and the neighbours' houses, which replace the Kenney pieces in this level. They have photo textures (ambientCG, CC0) or ones made for the game, surface detail, cut-out leaves and a gentle breeze.

- `BlenderSources/garden_textures.py` makes the textures and `Materials/Garden/materials.txt` (the list of materials).
- `BlenderSources/garden_level.py` (with `garden_kit.py` and `garden_pictures.py`) makes the models and preview pictures.
- Unity makes the materials from the list by itself, or use Robin > Make Garden Materials.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **The Old Oak** | Gameplay | trunk Ø2.4 m, 12 m tall | The hero tree. Gnarled trunk, chunky branches. Every branch you can stand on must sit exactly where today's branch boxes are. The canopy must stay off the camera and away from the nest. | ★★★ |
| Shed | Gameplay | about 8 × 5 × 7 m | Wooden shed with a door, a window and a felt roof you can walk on | ★★★ |
| Flower pot (terracotta) | Gameplay | Ø1.2 m, varied heights | Rim and soil on top; the flat top is a platform | ★★ |
| Bird bath | Gameplay | about 1.5 m | Stone bowl on a pedestal | ★★ |
| Garden hose and reel | Gameplay | reel 1.5 m | Hose reel with a coiled green hose; the spray stays an effect | ★★ |
| Pond edge stones and lily pads | Gameplay | pond about Ø14 m | A ring of stones; the lily pads are platforms | ★★ |
| Raised beds and path | Dressing/Gameplay | — | Timber-edged beds with veg rows | ★ |
| Trellis with climbing roses | Gameplay | matches the hedge lift | | ★ |
| Crates | Gameplay | 1.2 m cube | Slatted fruit crate | ★ |
| Fence panels | Dressing | — | Kenney fence is fine; custom is optional | ★ |

---

## Haunted House

A moonlit hall with a broken floor over a pit, a grand staircase, floating coffins and frames, ghosts, and the nest on the chandelier.

**Already covered:** floor and wall textures, Kenney graveyard pieces (gravestones, candles, carved pumpkins, urns, an old coffin, a ghost, a skeleton, lanterns).

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Chandelier** (nest holder) | Gameplay | about 5 m across | Iron chandelier with candles; the nest sits in its centre | ★★★ |
| Grand staircase with banister | Gameplay | match the steps | Carved wooden stairs, each step matching today's boxes | ★★★ |
| Ghost (wandering enemy) | Character | about 1.6 m | Sheet ghost with a wavy hem, arms as a separate mesh, glowing eyes | ★★★ |
| Floating coffin | Gameplay | 2 × 0.3 × 2 m platform | Coffin lying flat with a cross on the lid; the top must stay flat | ★★ |
| Floating picture frames | Gameplay | 2 × 0.3 × 1.6 m | Ornate gold frame laid flat, with a creepy portrait | ★★ |
| Broken floorboards and pit edge | Gameplay | match the boards | Splintered plank ends | ★★ |
| Candelabra | Dressing | 2 m | Three-armed brass candelabra | ★ |
| Grandfather clock, portraits, cobwebs | Dressing | — | Wall dressing | ★ |
| Balcony railing | Gameplay | match the rail | Turned posts | ★ |

---

## Soft Play

A bright play centre: ball pit, foam blocks, padded towers, rope bridges, a slide, trampolines and a lift.

**Already covered:** fabric floor, toy cars, cube-pet animals, a trophy, food toys.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| Padded tower | Gameplay | match each tower | Rounded foam padding, zip seams and netting sides | ★★★ |
| Rope bridge | Gameplay | match each bridge | Planks on ropes with net sides | ★★ |
| Tube slide | Gameplay | match the ramp | Twisty tube or open slide | ★★ |
| Trampoline | Gameplay | match the bounce disc | Padded frame with springs | ★★ |
| Ball pit wall | Gameplay | match | Soft rounded rim | ★ |
| Foam shapes (arch, wedge, cylinder) | Gameplay | match each | Rounded foam blocks | ★ |

---

## The House

A giant living room and kitchen: bouncy sofa cushions, wall shelves, bookcase, toy train, toaster and fridge.

**Already covered:** wooden floor, plaster walls, Kenney plants, lamp, teddy, books, radio, speaker, a cat and a dog.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Sofa** (seat, back, arms, bouncy cushions) | Gameplay | seat 5 × 2 × 12 m | Fabric sofa built in parts that match each box; the cushions are separate so they can squash | ★★★ |
| **Bookcase** (nest on top) | Gameplay | 5 × 7.9 × 3 m | Wooden bookcase; the shelves must line up with today's shelf boxes, filled with books | ★★★ |
| Fridge with opening door | Gameplay | match | Fridge body plus a separate door mesh on the hinge, with shelves inside | ★★★ |
| Toaster | Gameplay | 1.6 × 0.8 × 1.2 m | Chrome toaster with slots and a lever | ★★ |
| Kitchen table and chairs | Gameplay | top 6 × 0.2 × 6 m | Wooden table, ladder-back chairs | ★★ |
| Toy train and track | Gameplay (rides) | match | Wooden toy train; the carriage tops are flat platforms | ★★ |
| Wall shelves | Gameplay | match | Floating shelves with ornaments | ★ |
| TV and TV unit | Dressing/Gameplay | match | Flat-screen on a unit | ★ |
| Fruit bowl, plant pot | Gameplay | match | | ★ |

---

## Upstairs

A giant bedroom: bouncy bed, shelves over the headboard, wardrobe (nest), toy blocks, chest of drawers, desk, toy car and a wind-up robot.

**Already covered:** floor and walls, teddy, pillow, floor lamp, coat rack, boxes, books, a cat and a vintage toy car.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Bed** with duvet and pillows | Gameplay | 7 × 2.6 × 11 m | Wooden bed frame and a puffy patterned duvet; the top must be flat where you bounce | ★★★ |
| **Wardrobe** (nest on top) | Gameplay | 5 × 9 × 3 m | Tall wardrobe with doors and a carved top | ★★★ |
| Wind-up robot (enemy) | Character | about 1.5 m | Tin robot with a turning key in its back; separate arms and key | ★★★ |
| Chest of drawers | Gameplay | 4 × 4 × 4 m | Painted drawers with knobs | ★★ |
| Alphabet toy blocks | Gameplay | match each | Letter blocks in bright colours | ★★ |
| Desk and chair | Gameplay | top 4 × 0.2 × 2.5 m | | ★ |
| Toy box | Gameplay | 1.8 m cube | | ★ |
| Headboard shelves | Gameplay | match | | ★ |

---

## Snowy Village

Christmas night: cottages, presents, flying sleigh, jingle bell, grumpy snowmen, the green yeti, and a giant climbable Christmas tree.

**Already covered:** snow texture, Kenney snowy pines, wrapped presents, snowmen, reindeer, sled, candy canes, gingerbread people, nutcracker, lanterns, bench.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Green yeti** (enemy) | Character | about 3.5 m | Shaggy green yeti with big feet; arms as separate meshes. Your original character. | ★★★ |
| **Giant Christmas tree** (climbable) | Gameplay | match each tier | Tiers must stay the same flat-topped platforms, dressed with baubles, tinsel and a star on top | ★★★ |
| Cottages | Gameplay | match | Timber cottages with snowy roofs you can walk on and glowing windows | ★★★ |
| Flying sleigh | Gameplay (rides) | match | Santa-style sleigh with runners; flat seat | ★★ |
| Grumpy snowman (enemy) | Character | about 2 m | Snowman with a frown, a scarf and stick arms | ★★ |
| Jingle bell on post | Gameplay | match | Big brass bell | ★ |
| Lamp posts | Dressing | 3.5 m | Victorian lamp posts | ★ |
| Frozen pond | Gameplay | match | Icy disc with cracks | ★ |

---

## The Woods

A forest with a river, stepping stones, a log bridge, a raft, stumps, hedgehogs, fireflies, and the nest in a treehouse on the great tree.

**Already covered:** grass, Kenney trees (background), bushes, mushrooms, rocks, stumps, logs, tent, campfire, tools, bunnies and a monkey.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Great tree with treehouse** | Gameplay | trunk Ø2.4 m, 16 m tall | A massive trunk with the treehouse (floor, rails, roof) matching today's boxes, plus a rope ladder | ★★★ |
| Prickly hedgehog (enemy) | Character | about 0.9 m | Round spiky hedgehog with a cute snout | ★★★ |
| Raft | Gameplay (rides) | match | Lashed logs | ★★ |
| Log bridge | Gameplay | match | Mossy log | ★★ |
| Stepping stones | Gameplay | match | Flat river stones | ★★ |
| River banks | Dressing | — | Reeds and pebbles | ★ |
| Wind chime | Gameplay | match | Hanging bamboo chimes | ★ |
| Fireflies | Effect | — | Keep as glowing particles | — |

---

## Swimming Pool

An indoor pool: floating rings, diving board, waterslide tower, stands, fountain and a snappy crab.

**Already covered:** tiles, plaster walls, palm trees, potted plants, buoys, rowing boat, barrels, a fish, food.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Snappy crab** (enemy) | Character | about 1.2 m | Red crab; claws as separate meshes so they can snap | ★★★ |
| Waterslide tower | Gameplay | match | Tower with a twisting slide; the nest platform on top | ★★★ |
| Swim rings (floating) | Gameplay | match | Striped inflatable rings | ★★ |
| Diving boards | Gameplay | match | Board, ladder and springboard | ★★ |
| Spectator stands | Gameplay | match each step | Plastic bucket seats on each step | ★★ |
| Lilo, sun lounger, lifeguard chair | Gameplay | match | | ★ |
| Lane floats | Dressing | — | Rope with coloured floats | ★ |
| Pool fountain | Gameplay | match | | ★ |

---

## School

A giant classroom: desks, pencil and ruler bridges, a paper aeroplane, the teacher's desk, a blackboard ledge, a tall cupboard (nest), lockers and a snappy stapler.

**Already covered:** wood floor, plaster walls, books, apples, bookcase, trophy, statue, sign, a chick and a bunny.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Snappy stapler** (enemy) | Character | match | Stapler with a separate top half that opens and snaps | ★★★ |
| Pupil desks and chairs | Gameplay | top 3 × 0.2 × 2 m | Classic lift-lid desks and plastic chairs | ★★★ |
| Pencil bridge, ruler bridge | Gameplay | match | Giant hexagonal pencil, wooden ruler with marks | ★★★ |
| Paper aeroplane (rides) | Gameplay | match | Folded-paper plane with a flat back | ★★ |
| Teacher's desk | Gameplay | top 7 × 0.2 × 3 m | | ★★ |
| Blackboard and chalk ledge | Gameplay | match | Board with chalk drawings | ★★ |
| Lockers | Gameplay | 2 × 7 × 16 m | A row of lockers with vents and handles | ★★ |
| Globe | Dressing | match | | ★ |
| Tall cupboard (nest) | Gameplay | match | | ★★ |

---

## The Office

Desks, swivel chairs, computers, a printer, box files, an air vent, a water cooler, a photocopier and a robot vacuum.

**Already covered:** wood floor, walls, Kenney plants, bins, boxes, coat rack, mug, speaker, lamp, books, a parrot.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Robot vacuum** (enemy) | Character | match | Round vacuum with a bumper and a blinking light | ★★★ |
| Office desks | Gameplay | top 5 × 0.2 × 3 m | With a monitor, keyboard and laptop | ★★★ |
| Swivel chairs (spinning) | Gameplay | match | Separate seat so it can keep spinning | ★★ |
| Printer and cabinet | Gameplay | match | | ★★ |
| Box files / ring binders (climb) | Gameplay | match | | ★★ |
| Filing cabinets | Gameplay | 2 × 3–5 × 2 m | | ★★ |
| Photocopier, water cooler | Gameplay | match | | ★ |
| Bookshelf (nest) | Gameplay | match | | ★★ |
| Stress ball, stapler, pencil pot | Gameplay | match | | ★ |

---

## The Florist

A flower shop: giant sunflowers to climb, stepped flower stands, a hanging basket, a giant tulip bouncer, a till counter, a watering can, buckets and busy bees.

**Already covered:** wood floor, Kenney flowers, bushes, potted plants, planters, buckets, a caterpillar.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Giant sunflowers** (climb to the nest) | Gameplay | match each head | Stem with leaves; each flower head must be a flat disc where you land | ★★★ |
| **Busy bee** (enemy) | Character | about 0.8 m | Fuzzy striped bee; wings separate so they can buzz | ★★★ |
| Giant tulip (bouncer) | Gameplay | match | Petal cup with a flat bounce centre | ★★ |
| Flower stands (stepped) | Gameplay | match each step | Wooden tiered stands with buckets of flowers | ★★ |
| Hanging basket (rides) | Gameplay | match | Wicker basket with trailing flowers | ★★ |
| Shop counter and till | Gameplay | match | Old-fashioned till | ★ |
| Watering can | Gameplay | match | | ★ |
| Shop front and bell | Dressing | — | | ★ |

---

## The Kitchen

A family kitchen: chairs up to the table, the worktop with bubbling pans, kettle steam, a dresser (nest) and a runaway wind-up toaster.

**Already covered:** tile floor, wood worktops, Kenney food (fruit, cake, bread, pots, cheese...), bin, crate of bottles, a cat.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Wind-up toaster** (enemy) | Character | match | Toaster on little feet with a turning key; toast that pops | ★★★ |
| Welsh dresser (nest on top) | Gameplay | match | Dresser with plates on the rack | ★★★ |
| Kettle (steam ride) | Gameplay | Ø1.8 m, 1.6 m | Retro kettle; the steam stays an effect | ★★ |
| Hob with bubbling pans | Gameplay | match | | ★★ |
| Kitchen table and chairs | Gameplay | top 10 × 0.3 × 6 m | | ★★ |
| Wall cupboards | Gameplay | 7 × 3 × 3 m | | ★★ |
| Stand mixer | Gameplay | match | | ★ |
| Tap and sink | Gameplay | match | | ★ |
| Jelly (bouncer) | Gameplay | match | Wobbly jelly on a plate | ★ |

---

## The Moon

Low gravity: craters, moon rocks, floating rocks, a lander, the rocket with gantry (nest), a moon buggy, and the Earth in the sky.

**Already covered:** moon-dust texture, Kenney rocks, meteors, satellite dishes, alien, astronaut, spacecraft, robot, barrels, cannon, crates.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Rocket with gantry** (nest) | Gameplay | match | Classic finned rocket; gantry platforms must match | ★★★ |
| **Moon buggy** (moving) | Character | match | Six-wheeled buggy with a dish | ★★ |
| Lunar lander | Gameplay | match | Gold-foil lander with legs; the top is flat | ★★ |
| Crater rims | Gameplay | match | | ★ |
| Floating rocks | Gameplay | match | Flat-topped rocks | ★ |
| Earth | Dressing | — | A low-poly globe | ★ |

---

## Kids' Bedroom

A playroom: a bunk bed with a ladder, a toy train, a jack-in-the-box, a toy castle (nest on the tallest tower), a spinning top, a rocking horse, a night-light, a xylophone and a clockwork robot.

**Already covered:** wood floor, walls, teddy, toy cars, nutcracker, rocket, robot, astronaut, pirate chest and flag, pets.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Toy castle** (nest on top) | Gameplay | match each block and tower | Painted wooden castle blocks, turrets and battlements | ★★★ |
| **Clockwork robot** (enemy) | Character | match | Tin robot with a separate key and arms | ★★★ |
| Bunk bed and ladder | Gameplay | match | | ★★ |
| Jack-in-the-box (bouncer) | Gameplay | match | Box plus a separate jester head on a spring | ★★ |
| Toy train and track | Gameplay | match | | ★★ |
| Rocking horse | Gameplay | match | Separate rocker so it can rock | ★★ |
| Spinning top | Gameplay | match | | ★ |
| Xylophone (floor piano) | Gameplay | match each key | | ★ |
| Night-light | Dressing | — | | ★ |

## Pirate Cove

A sandy beach, a pirate ship at the end of a jetty (nest in the crow's nest), Skull Rock, a palm island, a blowing whale, buried treasure, a skeleton pirate, a pirate crab and a shark.

**Already made** (`BlenderSources/level_models.py`, "pirate"): 44 models covering the ship, sails, rigging, wheel, whale, jetty, crates, barrels, drums, palms, sandcastle, rowing boat, skull, rocks and treasure chests.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Skeleton pirate** (enemy) | Character | 1.7 m tall | Separate arms and cutlass so they can swing | ★★★ |
| **Captain Crab** (enemy) | Character | 1.1 m wide | Hat and eye patch | ★★★ |
| Shark (enemy) | Character | 2.6 m long | Mostly the fin shows | ★★ |
| Parrot | Character | 0.9 m tall | Sits on the stern rail | ★★ |
| Seagulls | Dressing | 2.3 m wingspan | | ★ |

---

## The Circus

Inside a stripy big top: a tall mast to climb, a high wire to the nest with a bouncy safety net under it, a circus ring, a carousel to ride, a trapeze, an elephant that squirts water when you find its peanuts, a high striker, a popcorn cart, a human cannonball and a clapping audience.

**Already made** (`BlenderSources/level_models.py`, "circus"): 37 models covering the tent walls, curtain, ring, podiums and tubs, masts, high wire, net, trampolines, trapeze, elephant, carousel and horses, high striker, popcorn cart and stands.

| Asset | Kind | Size | Notes | Priority |
|---|---|---|---|---|
| **Grumpy clown** (enemy) | Character | 2.4 m tall | On a unicycle. The wheel and juggling balls stay separate so they can turn | ★★★ |
| **Cheeky lion** (enemy) | Character | 1.7 m tall | Big mane, separate legs and tail | ★★★ |
| Runaway ball (enemy) | Character | 1.9 m across | Must stay round so it rolls | ★ |
| Audience | Dressing | 1.5 m tall | Three or four different people in party hats | ★★ |

---

## Totals

| Kind | Count | Priority ★★★ |
|---|---|---|
| Characters (players and enemies) | 20 | 15 |
| Gameplay pieces | about 110 | 25 |
| Dressing | about 21 | 0 |

## Suggested order

1. **Signature pieces** (★★★ in every level): the sweets, the nest, the robin and bear, the hub doors, and each level's nest-holder (Old Oak, bookcase, wardrobe, chandelier, rocket...). These are on screen the most.
2. **Enemies:** yeti, ghosts, crab, stapler, hedgehogs, bees, robot vacuum, toaster, robots. Original characters, and none of the free packs have them.
3. **One level at a time** for the rest: one Blender script per level in `BlenderSources/<level>.py`, exporting to `Assets/Resources/FreeAssets/Models/Custom/<Level>/`, then hooked up so it only shows in the New look.

## Pipeline notes

- Every model is made by a Python script for Blender, kept in `BlenderSources/`. Changing a colour or a size means editing the script and re-running it; nothing is hand-edited.
- Gameplay models are built from the box sizes in the level code (the sizes above), so they line up exactly with what you stand on.
- Origin at the bottom centre, about 1 Blender unit = 1 m. Export as FBX with flat shading and plain colour materials, to match Kenney's look.
- Classic look stays untouched; every custom model is New-look only.
- Test only when asked.
