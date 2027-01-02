"""Check the rebuilt street using actual mesh centres and saved camera poses."""
from math import dist
import bpy
from mathutils import Vector



def bounds(objects):
    pts = [obj.matrix_basis @ Vector(corner) for obj in objects for corner in obj.bound_box]
    return Vector(tuple(map(min, zip(*pts)))), Vector(tuple(map(max, zip(*pts))))


def check(town):
    scenes = {s.name[:2]: s for s in bpy.data.scenes}
    assert town == scenes['01'] and set(scenes) == {'01','02','03','04','05','06','07','08'}
    assert scenes['02'].camera.name.startswith('145 ') and scenes['03'].camera.name.startswith('146 ')
    assert scenes['04'].camera.name.startswith('179 ') and scenes['07'].camera.name.startswith('101 ')
    for scene in scenes.values():
        assert scene.camera in list(scene.objects)
        if scene.name[:2] not in ('05','06'):
            assert scene.render.resolution_x*3 == scene.render.resolution_y*4
    cams = {o.name[:3]:o for o in town.objects if o.type == 'CAMERA'}
    assert len(cams) == 57 and '101' not in cams
    assert all(abs(cams['173'].matrix_world[i][3] - x) < .0001 for i,x in enumerate((-8.8,-1.85,3.25)))
    from observations import LOOKS
    street = scenes['08']
    new = set(street.objects) - set(town.objects)
    if town.get('street_layout','').startswith('CIII ·'):
        from bridge_grade import LOOK
        LOOKS = LOOKS[:-1]+(LOOK,)
    if town.get('climb_study'):
        from climb_study import VIEWS
        LOOKS += VIEWS
    if town.get('estate_walks'):
        import estate
        LOOKS += estate.VIEWS
        estate.check(town)
    if town.get('estate_overviews'):
        import estate_finish
        estate_finish.verify(town)
    if town.get('rear_garden_finish'):
        import orchard
        orchard.verify(town)
        LOOKS += orchard.VIEWS
    if town.get('station_board'):
        import station_name
        station_name.verify(town)
        LOOKS += station_name.VIEWS
    if town.get('garden_grille'):
        import bower
        bower.verify(town)
        LOOKS += bower.VIEWS
    if town.get('upper_basin'):
        import basin_profile
        basin_profile.verify(town)
        LOOKS += basin_profile.VIEWS
    if town.get('mill_perspective'):
        import mill_perspective
        mill_perspective.verify(town)
        LOOKS += mill_perspective.VIEWS
    if town.get('dormer_ladder'):
        import dormer
        dormer.verify(town)
        new.remove(street.objects[dormer.NAME])
        LOOKS += dormer.VIEWS
    if town.get('copper_cheeks'):
        import copper
        copper.verify(town)
        LOOKS += copper.VIEWS
    if town.get('mill_hood'):
        import hood
        hood.verify(town)
        LOOKS += hood.VIEWS
    if town.get('factory_portico'):
        import portico
        portico.verify(town)
        LOOKS += portico.VIEWS
    if town.get('factory_threshold'):
        import threshold
        threshold.verify(town)
        LOOKS += threshold.VIEWS
    if town.get('cab_footboard'):
        import footboard
        footboard.verify(town)
        LOOKS += footboard.VIEWS
    if town.get('platform_edge'):
        import platform_edge
        platform_edge.verify(town)
        LOOKS += platform_edge.VIEWS
    if town.get('shop_return'):
        import landing_rail
        landing_rail.verify(town)
        LOOKS += landing_rail.VIEWS
    if town.get('street_scale'):
        import street_scale
        new -= street_scale.verify(town)
    if town.get('far_bank_profile'):
        import far_bank
        new -= far_bank.verify(town)
    if town.get('roof_profile'):
        import roof_profile
        new -= roof_profile.verify(town)
    if town.get('hotel_bend'):
        import hotel_bend
        new -= hotel_bend.verify(town)
    if town.get('broken_slope'):
        import scree
        new -= scree.verify(town)
    assert len(new) == len(LOOKS) and street.camera in new
    for label, eye, target, lens in LOOKS:
        view = street.objects['Street · ' + label]
        assert view in new and view.type == 'CAMERA' and view.data.lens == lens
        assert (view.location - Vector(eye)).length < .0001
        assert view.data.clip_start < .03 and view.data.clip_end >= 400
        ray = -view.matrix_basis.col[2].xyz
        assert ray.dot((Vector(target) - view.location).normalized()) > .99999
    plan = scenes['05']
    shared = set(plan.objects) - {plan.camera}
    assert shared == set(scenes['06'].objects) - {scenes['06'].camera}
    members = set(town.objects)
    assert all(o in members and o.visible_get() and not o.hide_render for o in shared)
    # Inactive overview scenes have stale world matrices on file open.
    view = plan.camera.matrix_basis.inverted()
    width = plan.camera.data.ortho_scale
    height = width * plan.render.resolution_y / plan.render.resolution_x
    for id, camera in cams.items():
        x,y,z = view @ camera.matrix_basis.translation
        u,v,d = .5+x/width, .5+y/height, -z
        assert 0 < u < 1 and 0 < v < 1 and d > 0, (id,u,v,d)

    print('Plan covers all',len(cams),'town cameras. Shared surfaces',len(shared))
    objects = town.objects

    def point(*prefixes):
        lo,hi = bounds(o for o in objects if o.name.startswith(prefixes) and o.visible_get())
        return (lo+hi)*.5

    gate = point('Battant -1 | panel', 'Battant 1 | panel')
    fountain = point('Cour • Vigie | font')
    rose = point('X 17 · Rosace')
    hotel = point('Hôtel • seuil')
    bakery = point('058 · Фонарь')
    notary = point('Étude • seuil')
    bridge = point('Pont • ferronnerie')
    road = -8.2
    for title, pt in zip(('notary','bakery lamp','hotel','gate','fountain','rose','bridge'),
                         (notary,bakery,hotel,gate,fountain,rose,bridge)):
        print(title, tuple(round(x,3) for x in pt))
    assert notary.x < bakery.x < gate.x < hotel.x < bridge.x < rose.x
    assert min(notary.y,bakery.y,hotel.y) > road > gate.y > fountain.y
    assert abs(gate.x-fountain.x) < .01 and abs(dist(gate.xy, fountain.xy)-24) < .02
    assert abs(bridge.x-16.6) < .1
    assert not any(o.name.startswith(('185 · Battant','186 · Battant','Резерв')) for o in shared)
    assert sum(o.name.startswith('Wall · bridge approach') for o in shared) == 40
    for i in ('053','059','061','067','102','173'):
        assert cams[i].data.clip_start < .1
    for code in ('061','185','186'):
        facing = -cams[code].matrix_basis.col[2].xyz
        assert facing.y < -.4
    print('Checked street sides, estate axis, bridge, gate states and separate camera groups.')


if __name__ == '__main__':
    bpy.context.view_layer.update()
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import seat, garden, roots, lamps, feet
    import alders, bankside, lake
    check(bpy.context.scene)
    alders.check()
    bankside.check()
    lake.check()
    import approach, lampside, shop_clean, junction
    approach.check()
    import verge
    verge.check()
    import sacristy, rear_grade, bend, canopy, ridge
    sacristy.check()
    rear_grade.check()
    import garden_walk
    garden_walk.check()
    bend.check()
    import through, spillway, vestry_light
    through.check()
    spillway.check()
    import quayside, gate_foot, climb_edge
    quayside.check()
    import mill_depth, hall_end
    mill_depth.check()
    hall_end.check()
    import hall_contacts
    hall_contacts.check()
    import wing_contacts
    wing_contacts.check()
    import wheel, bearing
    wheel.check()
    bearing.check()
    gate_foot.check()
    import mortar
    mortar.check()
    import key_stem
    key_stem.check()
    import street_apron
    street_apron.check()
    climb_edge.check()
    vestry_light.check()
    canopy.check()
    ridge.check()
    import gable, gallery, turn, rear_turn, station, entrance, check_station
    gallery.check()
    gable.check()
    import hotel_roof, paving, crossing
    hotel_roof.check()
    paving.check()
    if bpy.context.scene.get('street_layout','').startswith('CIII ·'):
        import bridge_grade, bridge_stone
        bridge_grade.check()
        bridge_grade.silhouettes()
        bridge_stone.check()
        if bpy.context.scene.get('bank_cover'):
            import bank_cover
            bank_cover.check()
    crossing.check()
    import crossings
    crossings.check()
    turn.check()
    rear_turn.check()
    station.check()
    entrance.check()
    check_station.check()
    lampside.check()
    shop_clean.check()
    junction.check()
    import apron
    apron.check()
    seat.verify()
    import court
    court.check()
    import slope
    slope.check()
    garden.check(bpy.data.objects[garden.PAVING])
    roots.check()
    lamps.check()
    feet.check()
    if bpy.context.scene.get('climb_study'):
        import climb_study, check_climb
        climb_study.check()
        check_climb.walk()
    if bpy.context.scene.get('road_flanks'):
        import flanks
        flanks.check(bpy.context.scene)
