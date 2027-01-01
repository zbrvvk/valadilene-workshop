# Is the crane floating?

[Workshop](../../README.md) · [Issue #3](https://github.com/zbrvvk/valadilene-workshop/issues/3) · [Reproduce the measurement](contact.py) · [Inspect the gallery stairs](../rebuild/WORKSHOP.md)

**The front shoe meets the floor in v84.** We measured a 2.3 mm overlap. The question still open is whether its position matches the PC game.

[![Crane and workshop seen from camera 079](../../docs/plates/viewport-079.jpg)](../../docs/plates/viewport-079.jpg)

In [079](../../docs/VIEWS.md#cam-079), look at the dark base to the right of the entrance. Its centre projects to about (578, 484) on an 800 × 600 frame, measured from the top left. The other three base centres are outside the picture.

[![Upper gallery with the floor hidden in camera 169](../../docs/plates/viewport-169.jpg)](../../docs/plates/viewport-169.jpg)

In [169](../../docs/VIEWS.md#cam-169), the gallery hides the lower level. None of the four centres projects into the camera frame. Look for an angle where you can see both a shoe and a floor joint before suggesting an adjustment.

## How to measure it

From a trusted checkout, download [the public scene](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84/Valadilene-LXXXIV-Community.blend) and run this command in the repository root.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P studies/crane/contact.py
```

The script groups the lowest corners of `Halle • pont roulant | noirH` into four shoes. At each centre and four points 95% of the way to its corners, it casts a ray down onto `Halle • relief | ardoise`. The shoe bottom is at Z = 10.0 mm and the sampled floor at Z = 12.3 mm. All 20 differences were −2.3 mm.

These samples check the original base meshes in the v84 file. They cannot establish where the support belongs in the reference image. [Cloud run](https://github.com/zbrvvk/valadilene-workshop/actions/runs/52670503038).
