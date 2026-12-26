# Kettlevale

Start with a ruined bakehouse, some old pots and a sourdough starter. Grind wheat, bake your first loaf and decide whether to eat it or spend it on research. As the farm grows, Pip the bakehouse mouse can help lay conveyors between the orchard, dairy and chocolate kitchen. Your last order is the Grand Banquet.

[Play on the Factorio Mod Portal](https://mods.factorio.com/mod/kettlevale) · [Watch the three animated scenes](https://kettlevale-gallery.netlify.app/) · [Read the changelog](mod/kettlevale/changelog.txt)

![A millstone, kneading trough and brick oven turn wheat into fresh loaves.](release/gallery/bakery.gif)

## Play

In Factorio 2.1.12 or later in the 2.1 series, open **Mods**, search for **Kettlevale** and install it. Disable Space Age, Quality, Elevated Rails and Recycler. Start a new map to play the overhaul.

If you already have a Kettlevale farm, back it up before updating. For early private builds called `farmtorio`, disable that build and enable Kettlevale in the same load. Check the farm before saving under a new name.

The [FAQ](release/portal/faq.md) covers play and compatibility. The [design reference](design/GAME-DESIGN.md) lists recipes, buildings, research costs and the banquet menu.

## Run from source

Copy [mod/kettlevale](mod/kettlevale) into the Factorio mods directory as `kettlevale`. Its `info.json` belongs directly inside that folder. Enable only one copy of the mod.

To build a distributable ZIP, run this from the repository root with Python 3.11 or newer.

```sh
python source/package_mod.py
```

The builder writes `dist/kettlevale_<version>.zip`, checks every member against the playable folder and prints the SHA-256 checksum. The repository includes the finished graphics, sounds and music. Packaging requires only the Python standard library.

## Development

- [mod/kettlevale](mod/kettlevale) contains the Lua prototypes, gameplay scripts, English locale, migrations and assets.
- [source/design.py](source/design.py), [source/gen_locale.py](source/gen_locale.py) and [source/menu/build.py](source/menu/build.py) generate the design tables, locale and ten main menu scenes. Run them from the repository root with NumPy and SciPy available.
- [source/art](source/art) contains the procedural Blender models and animation scripts. The rendering tools target Windows and Blender 5.3. The Python image tools also use Pillow. Intermediate renders stay local.
- [work/portal-motion](work/portal-motion) builds the three animated dioramas from the packed sprites. [release/gallery](release/gallery) contains the static gallery.

## Credits

Kettlevale is by craftwill. [Baketorio](https://mods.factorio.com/mod/baketorio) inspired the project. See the [MIT license](LICENSE) and the [recording credits](mod/kettlevale/SOUND-CREDITS.txt).
