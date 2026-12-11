from kit import *; import viewer
h1, G = viewer.scene_viewer(1780, 650)
h2 = viewer.image_viewer(1780, 650)
shoot([("zz-test-viewer", page(h1 + '<div style="height:20px"></div>' + h2, viewer.VCSS), 1910, 1400, True)])
