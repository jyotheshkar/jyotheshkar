# GitHub profile maintenance

The opening illustration is a script-free export of the TradeOps AI walkthrough. The same PNG is embedded in the two responsive SVGs. The second section contains the existing experience and education artwork. The final section lists two engineering disciplines based on the professional profile.

## Refresh the animation

1. In [TradeOps AI](https://github.com/jyotheshkar/TradeOps-AI), run `node tools/export.mjs` and `node --test tools/scene.test.mjs`.
2. Copy `docs/architecture.svg` to `assets/profile.svg` and `docs/architecture-mobile.svg` to `assets/profile-mobile.svg` in this repository.
3. When the master PNG changes, check both exports against the new original and update its expected digest in the validator. Revise the cache key in the README when replacing artwork.
4. Verify the preview on desktop and mobile. The link opens [the interactive version](https://jyotheshkar.github.io/TradeOps-AI/). The plate and the replay depict a simulated investigation.

## Rebuild locally

```sh
python scripts/import_brand_icons.py
python scripts/build_profile.py
python scripts/build_skill_circles.py
node scripts/build_expertise.mjs
python scripts/validate_profile.py
```

The career artwork uses the existing institution logos. The two engineering panels use native SVG text. Edit the entries in `scripts/build_expertise.mjs` to change the displayed skills. Their mobile layout stacks the same content.

[Older repository evidence charts](skill-circles.md) remain independently reproducible for historical comparisons. The [LinkedIn workflow](linkedin-architecture.md) is a previous project. Neither supplies the current overview. The validation job checks the poster, reduced motion, active profile links, both engineering headings, historical evidence calculations and private-data boundaries.
