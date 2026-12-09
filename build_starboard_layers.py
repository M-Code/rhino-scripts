"""
build_starboard_layers

Builds the starboard-plastic layer tree in the open document so parts can be
moved onto it with ChangeLayer before running eruid:

    06_Product-3D
      04_Finish
        Starboard
          Solids
          Cutout-curve    (red)

Any missing layer is created. Layers that already exist keep their colors,
except Cutout-curve, which is set to red whether it is new or not.
Nothing is selected, moved or saved. The doc is left dirty, so save it if you
want to keep the layers.

Configurable: PARENT_PATH and LEAF_COLORS near the top of
build_starboard_layers(). A color of None means Rhino's default for a new
layer and leaves an existing layer's color alone.

Note on eruid: inside a minted R-#####.3dm, eruid puts every solid and every
curve that is not on 08_Fabrication-2D or the ink layer onto the plain
06_Product-3D layer. So Cutout-curve is a source-file layer only. If those
curves are the cut path, they reach the master's fab layers only from
08_Fabrication-2D::Outside / Inside / Mark.

alias: starlayers -> _-RunPythonScript "C:/Projects/personal/rhino-scripts/build_starboard_layers.py"
"""

import System.Drawing
import Rhino
import scriptcontext as sc


def _ensure_layer(doc, full_path, color=None):
    """Find or create one layer by full path, creating parents as needed.

    Returns (layer_index, created). A color is applied only when given.
    """
    index = doc.Layers.FindByFullPath(full_path, -1)
    created = False
    if index < 0:
        parent_id = System.Guid.Empty
        if "::" in full_path:
            parent_path, name = full_path.rsplit("::", 1)
            parent_index, _ = _ensure_layer(doc, parent_path)
            parent_id = doc.Layers[parent_index].Id
        else:
            name = full_path
        layer = Rhino.DocObjects.Layer()
        layer.Name = name
        layer.ParentLayerId = parent_id
        if color is not None:
            layer.Color = color
        index = doc.Layers.Add(layer)
        if index < 0:
            raise RuntimeError("Rhino refused to add layer '{}'.".format(full_path))
        created = True
    elif color is not None:
        layer = doc.Layers[index]
        if layer.Color.ToArgb() != color.ToArgb():
            layer.Color = color
            doc.Layers.Modify(layer, index, True)
    return index, created


def build_starboard_layers():
    PARENT_PATH = "06_Product-3D::04_Finish::Starboard"  # configurable
    LEAF_COLORS = (  # configurable: (layer name, color or None)
        ("Solids", None),
        ("Cutout-curve", System.Drawing.Color.FromArgb(255, 0, 0)),
    )

    doc = sc.doc
    if doc is None:
        print("build_starboard_layers: no active document.")
        return

    for name, color in LEAF_COLORS:
        full_path = "{}::{}".format(PARENT_PATH, name)
        try:
            _, created = _ensure_layer(doc, full_path, color)
        except RuntimeError as error:
            print("build_starboard_layers FAILED: {}".format(error))
            return
        print("{} {}".format("created" if created else "exists:", full_path))

    doc.Views.Redraw()
    print("Done. Select parts and use ChangeLayer to move them onto Solids / Cutout-curve.")


if __name__ == "__main__":
    build_starboard_layers()
