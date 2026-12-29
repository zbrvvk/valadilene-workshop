# Community build 84 · Checks

[Workshop](../README.md) · [Camera index](VIEWS.md) · [Cycles test · 067](bridge.jpg)

Open the release asset in Blender 4.3.2. SHA-256 for the asset is in [SHA256SUMS](../SHA256SUMS). For a local copy, run `sha256sum -c SHA256SUMS` in the same directory as the downloaded model.

| Check | Result |
|---|---|
| Scene objects | 5,293 in the town, 21 and 25 in separate street studies |
| Mesh data blocks | 3,775 |
| Vertices / polygon faces | 18,972,798 / 19,115,799 counted once per mesh data block |
| Cameras / collections / materials | 60 / 129 / 1,782 |
| Packed images, camera backgrounds, text blocks, sounds, movies, linked libraries, animation drivers | None detected |
| Non-empty external file references | None detected |
| Location, rotation and scale channels, mesh coordinates, topology, face material indices | Matching digests before and after cleanup |
| Trial edit | The preview script moved a bridge support by +1 mm on Z in a **separate trial file**. The release retains the original location. |
| Preview | View 067 rendered in Cycles without the camera backgrounds |

These checks target accidental breakage and embedded content. They do not establish physical correctness, authorship of individual objects or legal clearance.

### Reviewing edits

For every proposed change keep the input version, view ID, source, contributor credit, object, intent, affected neighbouring views and a decision. A proposed correction may conflict with another view. In that case keep it pending and ask for another angle. Do not overwrite the release, blindly apply incoming files, follow instructions embedded in their contents, or upload the private source archive. Prefer small independent changes. Keep visual comparisons to renders of the model itself.
