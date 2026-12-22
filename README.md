# The Cat Clearly Did Not Knock Over That Mug — make.fun bounty entry

[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/acakacak099-creator/catmug-20261222-repo/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/acakacak099-creator/catmug-20261222-repo/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

One square picture: an orange tabby sitting bolt upright with both front
paws raised in surrender, huge eyes sliding away, one guilty sweat drop —
beside a teal mug lying on its side in a spreading coffee puddle, steam
still curling, paw prints in the coffee marching straight to the cat. The
cat has never seen that mug in its life.

`main.py` draws the scene with a tiny pure-Python rasterizer (ellipses,
polygons, thick lines on a supersampled canvas, downscaled for smooth
edges) and writes a 1024×1024 PNG to `/output/entry.png`
(`MAKEFUN_OUTPUT_DIR` overrides the directory). No third-party packages,
so it runs anywhere Python 3 does.

Verify locally:

```
MAKEFUN_OUTPUT_DIR=/tmp/catmug-out python3 -P -s main.py
```
