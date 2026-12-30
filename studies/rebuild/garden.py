"""Relay the loose garden stones between the pool and the manor path."""
import math

import bpy
import numpy as np

PAVING = 'Мощение · 1114'


def plan():
    # Keep the fountain rim, the crossing courses and the wall corner clear.
    # The flare south of the fork turns into the end face of Allée.015.
    points = []

    def row(x, y, count):
        for j in range(count):
            k = len(points)
            points.append((x + j * .246 + .005 * math.sin(k * 7.1),
                           y + .005 * math.sin(k * 5.43)))

    row(-35.85, -36.55, 4)
    row(-36.25, -36.80, 6)
    for j in range(11):
        row(-35.58 + .021 * math.sin(j * 2.3), -37.05 - j * .25, 4)
    for j in range(11):
        row(-35.58 + .021 * math.sin(j * 2.3), -41.38 - j * .25, 5 if 2 <= j <= 5 else 4)
    for i, (x, count) in enumerate((
        (-36.55, 7), (-36.83, 8), (-37.08, 9), (-37.12, 9), (-37.15, 9),
        (-37.15, 8), (-37.15, 7), (-37.15, 5), (-37.10, 4), (-37.00, 4),
        (-37.04, 4), (-36.86, 3), (-36.83, 3), (-36.75, 2),
    )):
        row(x, -44.28 - i * .25, count)
    return np.asarray(points)


def stones(obj):
    # Each irregular slab consists of three rings of ten vertices.
    mesh = obj.data
    if len(mesh.vertices) != 184 * 30:
        raise ValueError('Unexpected garden paving mesh')
    edges = np.empty((len(mesh.edges), 2), np.int32)
    mesh.edges.foreach_get('vertices', edges.ravel())
    if (edges[:, 0] // 30 != edges[:, 1] // 30).any():
        raise ValueError('Paving stones are connected')
    co = np.empty((184, 30, 3), np.float32)
    mesh.vertices.foreach_get('co', co.ravel())
    m = np.asarray(obj.matrix_basis)
    return co @ m[:3, :3].T + m[:3, 3]


def check(obj):
    p = stones(obj)
    centers = p[:, :, :2].mean(axis=1)
    radius = np.linalg.norm(p[:, :, :2] - centers[:, None, :], axis=2).max(axis=1)
    gaps = np.linalg.norm(centers[:, None, :] - centers[None, :, :], axis=2)
    gaps -= radius[:, None] + radius[None, :]
    np.fill_diagonal(gaps, np.inf)
    if gaps.min() < .005 or np.max(np.min(np.linalg.norm(
            centers[:, None, :] - plan()[None, :, :], axis=2), axis=1)) > .0001:
        raise ValueError('Paving clearance or placement check failed')
    print('Garden stones', len(p), 'minimum separation bound (m)', float(gaps.min()))


def build(reserve):
    obj = bpy.data.objects[PAVING]
    p = stones(obj)
    centers = p[:, :, :2].mean(axis=1)
    if not np.allclose(centers.mean(axis=0), [-35.879, -40.874], atol=.01):
        raise ValueError('Expected the estate in its new position')
    old = obj.copy()
    old.name = 'Source · ' + obj.name
    reserve.objects.link(old)
    obj.data = obj.data.copy()
    # Keep the local relief, original stone count, faces, slots and materials.
    order = np.argsort(-centers[:, 1], kind='stable')
    p[order, :, :2] = plan()[:, None, :] + .85 * (p[order, :, :2] - centers[order, None, :])
    inv = np.linalg.inv(np.asarray(obj.matrix_basis))
    local = p @ inv[:3, :3].T + inv[:3, 3]
    obj.data.vertices.foreach_set('co', local.astype(np.float32).ravel())
    obj.data.update()
    check(obj)
    return {PAVING}
