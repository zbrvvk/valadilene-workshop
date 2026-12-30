# Two bends in the street

[Question #1](https://github.com/zbrvvk/valadilene-workshop/issues/1) · [Town plan](../../docs/TOWN.md) · [Camera index](../../docs/VIEWS.md)

[145 in Cycles](../../docs/plates/145.jpg) · [146 in Cycles](../../docs/plates/146.jpg) · [Scene 02 in Blender](../../docs/plates/viewport-bend.jpg) · [Scene 03 in Blender](../../docs/plates/viewport-street.jpg)

**Can you match a building across two views?** These are Solid views of our rough models. Use the linked PC recording to check the buildings. A lamp or bench can appear more than once. A wall meeting a particular roof and drainpipe gives us more to go on.

[![146. A curved end wall, a small doorway and a tree by the road](146.jpg)](146.jpg)

[146 · 00:17:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1041). Behind the large foreground lamp, look for a tall window above a stone base. Follow that façade to the right, towards the recessed entrance.

[![058. The bakery and the building beyond it on the right](058.jpg)](058.jpg)

[058 · 00:17:55](https://archive.org/details/PC_Longplay_382_Syberia?t=1075). At the right edge, compare the stone base and the tall windows. The view cuts off before we can follow the whole frontage. The resemblance alone cannot place 146.

[![145. Two adjacent bays, a bench and a tower around the bend](145.jpg)](145.jpg)

[145 · 01:14:15](https://archive.org/details/PC_Longplay_382_Syberia?t=4455). Here the low pair of bays has a high neighbour with outside steps. Can you see that same sequence on the approach to the forest gate?

[Tell us which details match or rule out a match](https://github.com/zbrvvk/valadilene-workshop/issues/1). A useful reply names two fixed details, the order they appear in and a timestamp.

In v84.1, **058** is in scene 01. **145** and **146** are separate studies in scenes 02 and 03. The two cameras sit at (0, 0, 3.35) and (0, 0, 2.60) m in their respective scenes. Those heights are local to the studies. Neither camera has a position on the town plan.

## Which side faces the factory?

[The factory gate study](../gate/README.md) uses the long view at 00:17:33 and the return at 01:13:43 to test the two sides of the street. The small projecting gable in 146 is a candidate landmark. The exact positions of 145 and 146 remain open.

## Why a second angle matters

Viewed from the street, both upstairs windows on the small house seem to fit. From the side you can see the sills hanging away from the curved wall.

<p align="center">
<a href="before.jpg"><img src="before.jpg" width="49%" alt="Original model with straight frames projecting away from the bowed wall"></a>
<a href="after.jpg"><img src="after.jpg" width="49%" alt="The same windows following the angle of the brickwork"></a>
</p>

**Left** · v84.1. **Right** · the correction in [v84.2](../../docs/BUILD.md). We isolated the same mesh in Blender and used the same camera and plain materials in both images. The side view is for inspection. We have no corresponding side view from the game.

In [146 at 00:17:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1041), look for the two small windows above the red door. The reference gives us their outline. The depth of each surround comes from the curved wall in our model.

| Surround | Largest gap sampled at the back before fitting | After fitting |
|---|---:|---|
| Left window | 46.9 cm | Inside the wall |
| Right window | 49.7 cm | Inside the wall |
| Door | 4.4 cm | Inside the wall |

The [fitting script](../../tools/seat.py) measures along rays from camera 146. Before fitting it checks the 21 rear outline vertices of each surround. It then moves the frames along those rays and extends the rear stone edges into the wall. It checks 210 points per side on each surround. All sampled front edges are clear of the wall and all sampled back edges pass into it. The largest displacement in the 800 × 600 view is below 0.001 pixel. The test uses the base mesh before bevels.

The wall is still a study. Fitting the frames tells us nothing about where the street belongs. [Can you locate it from a second view?](https://github.com/zbrvvk/valadilene-workshop/issues/1)
