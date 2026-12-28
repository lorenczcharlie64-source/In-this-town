"""Tabletop town. Instanced rounded solids, articulated actors and two-pass lighting.

Distances are in toy units, Y up. The central door faces +Z. The GPU scene
contains no downloaded models, textures or executable project content.
"""

import functools
import math
import random
import shutil
import subprocess
import sys
from math import cos, pi, sin

import moderngl as gl
import numpy as np

# Each instance supplies a rigid transform, dimensions, corner radius and paint.
# The shared mesh has vertices on the unit sphere centred at each box corner.
VERT = """
#version 330
in vec3 corner, normal;
in mat4 model;
in vec4 dimensions, paint;
uniform mat4 vp;
out vec3 position, n;
out vec4 color;
void main() {
    float r = dimensions.w;
    vec3 p = corner * (dimensions.xyz * 0.5 - vec3(r)) + r * normal;
    position = (model * vec4(p, 1.0)).xyz;
    n = mat3(model) * normal;
    color = paint;
    gl_Position = vp * vec4(position,1);
}
"""

FRAG = """
#version 330
in vec4 color;
in vec3 position, n;
out vec4 frag;
uniform sampler2DShadow depth;
uniform mat4 lightVP;
uniform vec3 eye, sun, horizon, grade;
uniform float intensity;
void main() {
    vec3 N = normalize(n);
    vec3 V = normalize(eye-position);
    vec3 L = normalize(sun);
    vec3 p = (lightVP * vec4(position+N*.012, 1.)).xyz*.5+.5;
    float occlusion = 1.;
    if (abs(p.x-.5)<.49 && abs(p.y-.5)<.49) {
        p.z -= .0005;
        vec2 o=vec2(.00053,.00026);
        occlusion=.25*(texture(depth,p+vec3(o,0))+texture(depth,p-vec3(o,0))+
          texture(depth,p+vec3(o.y,-o.x,0))+texture(depth,p-vec3(o.y,-o.x,0)));
    }
    float nl = max(0.,dot(N,L));
    float rim = pow(1.-max(dot(N,V),0.),4.);
    vec3 ambient = mix(vec3(.54,.38,.42),vec3(.76,.82,1.),N.y*.5+.5);
    vec3 key = vec3(.62,.45,.25)*occlusion*nl;
    vec3 lit = color.rgb * (ambient+key) * grade;
    float shine = pow(max(dot(N,normalize(L+V)),0.),36.)*occlusion;
    lit += vec3(.95,.63,.4)*(shine*.17 + rim*.18*max(N.y+.5,0.));
    vec3 lamp = vec3(0,2.7,-1.6)-position;
    lit += vec3(1.,.48,.15)*max(dot(N,normalize(lamp)),.1)*intensity/(1.+dot(lamp,lamp));
    if (color.a < 0.) lit = color.rgb * (1.0+.15*N.y);
    else lit = mix(lit, color.rgb * 1.12, color.a);
    float fog = 1.-exp(-.002*pow(max(length(eye-position)-5.,0.),2.));
    frag=vec4(mix(lit,horizon,fog),1.);
}
"""

SKY = """
#version 330
out vec2 uv;
void main() {
    uv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    gl_Position = vec4(uv * 2.-1.,.9999,1.);
}
"""
GRADIENT = """
#version 330
in vec2 uv;
out vec4 frag;
uniform vec3 top, horizon;
void main() {
    frag=vec4(mix(horizon,top,smoothstep(.45,1.05,uv.y)),1.);
}
"""


def _mesh():
    vertices, indices = [], []
    for axis in range(3):
        for sign in [-1, 1]:
            offset = len(vertices)
            steps = [-1, -0.42, -0.0, 0.0, 0.42, 1]
            for i, x in enumerate(steps):
                for j, y in enumerate(steps):
                    q = np.roll([x, y, sign], axis)
                    vertices.append([*np.copysign(1, q), *(q / np.linalg.norm(q))])
                    k = offset + i * 6 + j
                    if i < 5 and j < 5:
                        indices.extend([k, k + 1, k + 6, k + 1, k + 7, k + 6])
    return np.array(vertices, "f4"), np.array(indices, "i4")


def pose(x=0, y=0, z=0, yaw=0, pitch=0, roll=0):
    a, b = cos(yaw), sin(yaw)
    c, d = cos(pitch), sin(pitch)
    e, f = cos(roll), sin(roll)
    return np.array(
        [
            [a * e + b * d * f, b * d * e - a * f, b * c, x],
            [c * f, c * e, -d, y],
            [a * d * f - b * e, a * d * e + b * f, a * c, z],
            [0, 0, 0, 1],
        ],
        "f4",
    )


@functools.lru_cache(None)
def rgb(value):
    return tuple(v / 255 for v in bytes.fromhex(value))


class Set:
    def __init__(self):
        self.instances = []
        self.root = pose()

    def box(self, x, y, z, w, h, d, paint, r=0.045, yaw=0, pitch=0, roll=0, glow=0):
        mat = self.root @ pose(x, y, z, yaw, pitch, roll)
        self.instances.append(
            (
                *mat.T.flat,
                w,
                h,
                d,
                min(w * 0.49, h * 0.49, d * 0.49, r),
                *rgb(paint),
                glow,
            )
        )

    def data(self):
        return np.asarray(self.instances, "f4")


CREAM, INK, MINT, GOLD = "fff1ce", "242038", "73cdb0", "ffbe25"


def house(s, x, z, paint, roof, main=False):
    s.root = pose(x, 0, z)
    b = s.box
    b(0, 3, -2.6, 8, 6, 5.2, paint, 0.12)
    b(0, 0.18, -2.6, 8.15, 0.36, 5.4, "587076")
    for side in (-1, 1):
        b(3.93 * side, 3, 0, 0.25, 6, 0.24, CREAM)
        b(2.17 * side, 7.25, -2.5, 5.28, 0.38, 6.4, roof, 0.12, roll=-side * 0.59)
        b(2.17 * side, 7.28, 0.76, 5.3, 0.26, 0.18, CREAM, roll=-side * 0.59)
        for y in (1.92, 4.68):
            wx = side * 2.58
            b(wx, y, 0.05, 1.65, 1.9, 0.22, CREAM)
            b(wx, y, 0.17, 1.42, 1.69, 0.08, "ffb456", glow=0.7)
            b(wx, y, 0.225, 0.08, 1.7, 0.08, CREAM)
            b(wx, y, 0.225, 1.42, 0.08, 0.08, CREAM)
            b(wx, y - 0.99, 0.21, 1.88, 0.17, 0.4, CREAM)
            for a in [-1, 1]:
                b(wx + 0.99 * a, y, 0.06, 0.28, 1.8, 0.13, roof)
        for i in range(4):
            b(
                side * (2 + i * 0.5),
                0.44,
                0.62,
                0.76,
                0.7 + 0.24 * (i % 2),
                0.9,
                "478865",
                0.31,
            )
            b(side * (2 + i * 0.5), 0.89, 0.65, 0.15, 0.18, 0.16, "ff8e7c", 0.08)
    for i in range(12):
        b(0, 6 + i * 0.2, -2.62, 7.9 - 0.64 * i, 0.26, 5.2, paint)
    b(0, 6.98, 0, 1.16, 1.16, 0.2, CREAM, 0.57)
    b(0, 6.98, 0.095, 0.96, 0.96, 0.2, "ffb456", 0.48, glow=0.7)
    b(2.88, 7.58, -4, 0.85, 2.5, 0.8, "b66054")
    b(2.88, 8.83, -4, 1.05, 0.22, 0.94, CREAM)
    # Portico and paneled door
    b(0, 1.85, 0.08, 2.99, 3.7, 0.28, CREAM)
    b(0, 1.78, 0.245, 2.5, 3.56, 0.19, "553848")
    b(0, 3.96, 0.26, 3.42, 0.21, 0.88, roof)
    b(0, 3.8, 0.23, 3.16, 0.15, 0.64, CREAM)
    if not main:
        b(0, 1.75, 0.35, 2.4, 3.5, 0.14, roof)
    for a in [-1, 1]:
        b(1.61 * a, 2.48, 0.27, 0.12, 0.85, 0.37, INK)
        b(1.61 * a, 2.48, 0.48, 0.33, 0.58, 0.33, "ffca59", 0.1, glow=0.9)
        b(1.61 * a, 2.81, 0.48, 0.44, 0.13, 0.44, INK)
        b(1.61 * a, 2.16, 0.48, 0.37, 0.11, 0.37, INK)
    s.root = pose()


@functools.lru_cache(1)
def landscape():
    rng = random.Random(11)
    s = Set()
    b = s.box
    b(0, -0.26, 0, 70, 0.5, 56, "94bc70")
    for z in [5, 13]:
        b(0, -0.08, z, 70, 0.16, 4.8, "67677b")
        for i in range(-10, 11):
            b(i * 2.8, 0.012, z, 1.42, 0.023, 0.12, "ffdfa3")
        for side in [-1, 1]:
            for x in range(-10, 11):
                b(x * 1.6, 0.02, z + side * 2.96, 1.57, 0.18, 1.32, "dbc9b0")
    house(s, 0, -2.6, MINT, "394674", True)
    for i in [-2, -1, 1, 2]:
        house(s, 11 * i, -4 + abs(i) % 2, ("e9907f", "8ab3cd", "fac872")[i % 3], "a34643")
    for x in (-6.1, 5.9, -11, 11, -4.6, 4.6, 14, -16.2):
        z = rng.uniform(-1.8, 1.4)
        b(x, 1.72, z, 0.42, 3.5, 0.42, "84543b")
        for dx, dy, dz in [
            (0, 4.7, 0),
            (-0.74, 3.4, -0.05),
            (0.73, 3.5, 0.16),
            (0.1, 3.27, 0.83),
        ]:
            b(
                x + dx,
                dy,
                z + dz,
                2.09,
                2.2,
                2.19,
                rng.choice(["49886d", "719940", "91be5b", "f59744"]),
                0.78,
                yaw=dx,
            )
    for side in [-1, 1]:
        for i in range(16):
            b(side * (2.65 + i * 0.37), 0.58, 1.61, 0.24, 1.16, 0.14, CREAM, 0.06)
        b(side * 5.45, 0.71, 1.56, 5.79, 0.19, 0.17, CREAM)
        for i in range(32):
            x = side * rng.uniform(1.68, 5.14)
            z = rng.uniform(-0.89, 1.96)
            b(x, 0.12, z, 0.12, 0.27, 0.08, "518541", roll=rng.uniform(-0.44, 0.44))
            if i % 2:
                b(
                    x,
                    0.28,
                    z,
                    0.16,
                    0.14,
                    0.18,
                    rng.choice([GOLD, CREAM, "ff7654"]),
                    0.06,
                )
    return s.data()


def door(s, openness):
    s.root = pose(-1.21, 0, -2.28, yaw=openness * 1.49)
    b = s.box
    b(1.21, 1.77, 0.04, 2.42, 3.54, 0.15, GOLD)
    for x in [0.64, 1.78]:
        for y in [0.83, 2.66]:
            b(x, y, 0.12, 0.88, 1.31, 0.08, "dc8115")
            b(x, y, 0.16, 0.78, 1.21, 0.1, "ffca30")
    b(1.21, 1.73, 0.19, 0.73, 0.19, 0.12, "9c5428")
    b(2.09, 1.61, 0.19, 0.24, 0.44, 0.11, "854535")
    b(2.09, 1.67, 0.32, 0.24, 0.24, 0.28, "ffd380", 0.115)
    s.root = pose()
    b(0, 1.77, -2.273, 2.4, 3.52, 0.03, "ffda86", glow=1)


def kid(
    s,
    who,
    x,
    z,
    yaw,
    time,
    walk=0,
    reach=0,
    wave=0,
    tilt=0,
    smile=False,
    shadow=False,
    gaze=0,
    talk=0,
    point=False,
    lift=0,
):
    # Separate pelvis, shoulder, neck and wrist transforms. Walk phase is
    # distance-based, so the foot stride holds as the camera speed changes.
    bob = lift - 0.017 * abs(sin(walk))
    s.root = body = pose(x, bob, z, yaw)
    skin, jacket, hair = {
        "kit": ("cf8a64", "367ec2", "211931"),
        "nell": ("b56541", GOLD, "321f2b"),
        "mayor": ("ffc399", "293560", "d4d1c6"),
    }.get(who, ("b56541", "fa513b", "321f2b"))

    def b(*args, **kw):
        if shadow:
            args = (*args[:6], "332153", *args[7:])
            kw["glow"] = -1
        s.box(*args, **kw)

    for side in [-1, 1]:
        s.root = body @ pose(side * 0.209, 0.67, 0, pitch=0.44 * side * sin(walk))
        b(0, -0.26, 0, 0.368, 0.61, 0.42, "29325a", 0.077)
        b(0, -0.548, 0.061, 0.397, 0.205, 0.62, CREAM if who != "mayor" else INK, 0.077)
        b(0, -0.618, 0.061, 0.403, 0.073, 0.625, "cc9a73")
    s.root = body
    b(0, 0.99, 0, 0.918, 0.831, 0.608, jacket, 0.117)
    b(0, 0.677, 0.302, 0.77, 0.055, 0.046, "d44037" if who == "lea" else CREAM)
    b(0, 0.987, 0.312, 0.042, 0.785, 0.044, CREAM)
    if who == "lea":
        b(0, 1.01, -0.391, 0.833, 0.826, 0.451, "148788", 0.13)
        for a in [-1, 1]:
            b(0.34 * a, 1.136, 0.30, 0.107, 0.513, 0.09, "119b92")
            b(0.34 * a, 1.37, 0.02, 0.108, 0.091, 0.596, "119b92")
            b(0.34 * a, 1.012, 0.358, 0.12, 0.092, 0.04, GOLD)
    if who == "mayor":
        b(0, 1, 0.351, 0.18, 0.99, 0.04, "da4534", roll=0.75)
        for y in [0.78, 1.1, 1.32]:
            b(0.23, y, 0.336, 0.077, 0.077, 0.047, GOLD)
    for side in [-1, 1]:
        s.root = body @ pose(
            side * 0.58,
            1.246,
            0,
            pitch=-side * 0.4 * sin(walk) - (reach if side < 0 else 0),
            roll=side * (0.082 + (0.009 * sin(time * 5)) + (wave if side > 0 else 0)),
        )
        b(0, -0.197, 0, 0.317, 0.57, 0.426, jacket, 0.096)
        b(0, -0.451, 0, 0.309, 0.106, 0.409, CREAM)
        b(0, -0.579, 0, 0.289, 0.27, 0.32, skin, 0.106)
        if point and side > 0:
            b(0, -0.761, 0, 0.117, 0.209, 0.124, skin, 0.056)
    s.root = body @ pose(
        0,
        1.848 + 0.012 * sin(time * 4),
        0,
        yaw=gaze,
        pitch=0.04 * sin(3 * time),
        roll=tilt + 0.019 * cos(4 * time),
    )
    b(0, 0, 0, 1.228, 1.015, 0.968, skin, 0.218)
    b(0, 0.422, -0.027, 1.355, 0.43, 1.071, hair, 0.182)
    bobcut = who in ("lea", "nell")
    b(0, -0.044, -0.361, 1.346, 1.081 if bobcut else 0.846, 0.438, hair, 0.14)
    b(-0.253, 0.375, 0.439, 0.82, 0.311, 0.235, hair, 0.122, roll=0.16)
    b(0.348, 0.344, 0.432, 0.496, 0.239, 0.207, hair, 0.095, roll=-0.21)
    for side in [-1, 1]:
        b(
            side * 0.592,
            0.013 if bobcut else 0.199,
            0.008,
            0.209,
            1.067 if bobcut else 0.509,
            0.815,
            hair,
            0.099,
        )
        if who == "kit":
            b(side * 0.261, -0.052, 0.489, 0.459, 0.357, 0.066, INK, 0.031)
            b(side * 0.261, -0.052, 0.523, 0.383, 0.277, 0.035, "f3c093")
            b(0, -0.047, 0.52, 0.15, 0.055, 0.055, INK)
        if who == "lea":
            b(
                side * 0.553,
                0.16,
                0.434,
                0.154,
                0.066,
                0.083,
                "ffaf31",
                roll=side * -0.23,
            )
        blink = 1 - 0.945 * max(0, 1 - abs((time + (side * 0.002)) % 3.05 - 2.17) / 0.097)
        x = 0.238 * side
        z = 0.563 if who == "kit" else 0.509
        if shadow:
            s.box(x, -0.067, z, 0.131, 0.214 * blink, 0.054, "ffce44", 0.05, glow=1)
            continue
        b(x, -0.071, z, 0.138, 0.212 * blink, 0.067, "211629", 0.056)
        if blink > 0.56:
            b(x - 0.021, -0.031, z + 0.035, 0.047, 0.057, 0.018, "fff7e4", glow=0.84)
        b(
            x,
            0.133,
            z,
            0.179,
            0.048,
            0.04,
            "382336",
            roll=side * (-0.3 if not smile else 0.1),
        )
        b(side * 0.398, -0.182, 0.471, 0.149, 0.072, 0.033, "df755a")
    if not shadow:
        b(0, -0.259, 0.493, 0.136, 0.046 + talk, 0.027, "532439")
        if smile:
            for side in [-1, 1]:
                b(
                    side * 0.084,
                    -0.235,
                    0.493,
                    0.089,
                    0.042,
                    0.026,
                    "532439",
                    roll=0.7 * side,
                )
    s.root = pose()


def dial(s, x, fill, scale):
    """An empty ring is the zero score. Shrink the whole dial when disabled."""
    if scale < 0.04:
        return
    b = s.box
    for j in range(32):
        angle = (j + 0.5) * pi / 16
        b(
            x + 0.30 * scale * sin(angle),
            2.99 + 0.30 * scale * cos(angle),
            0.58,
            0.092 * scale,
            0.086 * scale,
            0.08 * scale,
            GOLD if j / 32 < fill else "596485",
            0.03,
            roll=-angle,
            glow=0.89,
        )


def lunch(s, cue, t, beat, clock, actor):
    """Lunch counter, score dials and tabletop inserts."""
    b = s.box
    # A striped canopy and rail separate the food stand from the street.
    for i in range(-7, 8):
        b(
            i * 0.59,
            3.64,
            -1.22,
            0.59,
            0.132,
            2.1,
            "df6953" if i % 2 else CREAM,
            pitch=0.18,
        )
        b(i * 0.59, 3.32, -0.23, 0.59, 0.38, 0.14, "df6953" if i % 2 else CREAM, 0.071)
    for x in [-3.7, 3.7]:
        b(x, 1.7, -0.19, 0.122, 3.4, 0.122, INK)
    for x in [-1.68, 1.68]:
        b(x, 0.51, 1.51, 0.16, 1.02, 1.01, "6f4442")
    for i in range(4):
        b(0, 0.964, 1.08 + 0.31 * i, 3.98, 0.129, 0.29, "ba7554")
    for x in [-0.93, 0.93]:
        b(x, 1.06, 1.58, 1.23, 0.082, 0.865, "89cacf", 0.04)
    actor(
        -0.92,
        0.45,
        0.42,
        gaze=0.24 * sin(clock),
        reach=0.83 if cue == "press" else 0,
        smile=cue in ("ask", "press"),
        talk=0.037 * abs(sin(clock * 7)),
    )
    actor(
        0.92,
        0.45,
        -0.38,
        "kit",
        gaze=-0.12,
        reach=1.37 if cue in ("button", "off", "key") else 0,
        smile=cue in ("ask", "press", "key"),
        talk=0.067 * abs(sin(clock * 8)),
    )
    dial(s, -0.92, 1, 1 - beat if cue == "press" else 1)
    if cue in ("dial", "zero", "hide", "gone"):
        dial(
            s,
            0.92,
            1 if cue == "dial" else 1 - beat if cue == "zero" else 0,
            1 - beat if cue == "gone" else 1,
        )
    # Sandwich, soup and orange.
    for i, c in enumerate(["e4b66f", "6db654", "ea7247", "ffc984"]):
        b(-1.23, 1.147 + i * 0.084, 1.58, 0.48, 0.085, 0.49, c)
    b(0.88, 1.25, 1.63, 0.589, 0.32, 0.59, CREAM, 0.14)
    b(0.88, 1.414, 1.63, 0.448, 0.023, 0.448, "e56846")
    b(1.35, 1.27, 1.34, 0.36, 0.36, 0.36, "ff9b2b", 0.176)
    if cue in ("button", "off", "roll", "key", "ask", "press"):
        bx = 0.42 - 0.97 * beat if cue == "button" else -0.55
        b(bx, 1.146, 1.72, 0.223, 0.094, 0.223, GOLD, 0.044, glow=0.68)
    if cue in ("hide", "roll", "key", "ask", "press"):
        x = -1.6 - 0.42 * beat if cue == "hide" else -0.29
        y = 0.44 if cue == "hide" else 1.07
        if cue == "hide":
            b(x, y - 0.26, 1.29, 0.58, 0.46, 0.61, "188577")
        b(x, y, 1.29, 0.39, 0.115, 0.36, INK)
        b(x, y + 0.23, 1.29, 0.131, 0.393, 0.145, GOLD)
        b(x, y + 0.41, 1.29, 0.45, 0.156, 0.404, GOLD)
        if cue not in ("hide", "roll"):
            b(0.88, 1.46, 1.64, 0.312, 0.312, 0.312, GOLD, 0.155)
        else:
            u = 0 if cue == "hide" else beat
            b(
                x + u * 1.18,
                y + 0.59 + 0.28 * sin(u * pi) - 0.195 * u,
                1.29 + u * 0.34,
                0.31,
                0.31,
                0.31,
                GOLD,
                0.154,
            )
    if cue in ("key", "ask", "press"):
        x = 0.34 - 0.988 * beat if cue == "key" else -0.648
        b(x, 1.16, 1.77, 0.21, 0.21, 0.074, "a5e1f6")
        b(x + 0.217, 1.16, 1.77, 0.31, 0.058, 0.074, CREAM)
        b(x + 0.356, 1.11, 1.77, 0.063, 0.101, 0.076, CREAM)
    if cue in ("button", "roll", "key"):
        return (1.2 - 1.54 * t, 2.84, 5.4 - 0.56 * t), (0, 1.38, 1.51)
    if cue == "zero":
        return (1.5 - 0.92 * t, 2.42, 6.32 - 1.1 * beat), (0.85, 2.26, 0.42)
    if cue == "hide":
        return (-3.56 + 1.01 * t, 1.19, 5.12), (-1.37, 1.024, 0.42)
    return (
        -1.56 + 2.7 * t,
        2.68,
        9.5 - 0.81 * t if cue != "press" else 9.5 + 1.7 * t,
    ), (0, 1.63, 0.81)


def parade(s, cue, t, beat, clock, actor):
    """Festival street with pennants and hand props."""
    b = s.box
    for x in [-3, 3]:
        b(x, 1.96, -0.41, 0.136, 3.96, 0.136, INK)
        b(x, 3.99, -0.41, 0.26, 0.26, 0.26, GOLD, 0.125)
    for j in range(-8, 9):
        x = j * 0.354
        y = 3.39 + 0.066 * x * x
        b(x, y, -0.41, 0.38, 0.047, 0.04, INK, roll=0.132 * x)
        b(
            x,
            y - 0.178,
            -0.41,
            0.274,
            0.351,
            0.074,
            (GOLD, "e25964", "4a8eae")[j % 3],
            0.031,
            pitch=0.24 * sin(j + clock * 4),
            roll=0.132 * x,
        )
    voice = cue == "voice"
    x = 0 if voice else -0.93
    walking = cue in ("march", "stamp", "clap", "cut", "plan")
    phase = 4 * pi * beat if walking else 0
    z = 0.23 + 0.79 * beat if cue == "march" else 0.23
    actor(
        x,
        z,
        0.21,
        walk=phase,
        smile=cue in ("yes", "march", "medal", "plan"),
        wave=2.16 + 0.29 * sin(clock * 6) if cue in ("yes", "march") else 0,
        talk=0.094 * abs(sin(clock * 8)) if cue == "lie" else 0,
    )
    if not voice:
        actor(
            0.93,
            z,
            -0.48,
            who="mayor",
            smile=True,
            walk=phase,
            reach=1.29 + 0.49 * sin(clock * 8) if cue in ("clap", "march", "medal") else 0,
        )
    if cue in ("voice", "lie"):
        w = 0.22 if voice else 0.22 * max(0.01, 1 - beat * 2)
        b(
            x + 0.22,
            1.51 + 0.051 * sin(clock * 4),
            0.93,
            w,
            w,
            w,
            "ffdc62",
            w / 2,
            glow=1,
        )
    if cue in ("yes", "cut"):
        u = beat * 1.61 if cue == "cut" else 0
        for a in [-1, 1]:
            b(
                a * (1.52 + 0.45 * u),
                1.21 - 0.66 * u,
                1.18,
                3.06,
                0.16,
                0.046,
                "ee363c",
                roll=a * 0.47 * u,
            )
    if cue in ("medal", "plan"):
        u = beat if cue == "medal" else 1
        b(
            0.41 - 1.39 * u,
            1.43 - 0.27 * u,
            0.658,
            0.273,
            0.273,
            0.091,
            GOLD,
            0.044,
            glow=0.61,
        )
    if cue in ("plan", "late"):
        b(0.84, 1.19, 0.91, 1.13, 0.724, 0.079, CREAM)
        if cue == "plan":
            for a in [-1, 1]:
                b(0.61, 1.19, 0.964, 0.063, 0.563, 0.039, "cc3d32", roll=a * 0.73)
                b(1.11 + 0.082 * a, 1.17 + 0.064 * a, 0.964, 0.097, 0.242, 0.037, INK)
        else:
            b(0.64 + 0.13 * beat, 1.177, 0.963, 0.381, 0.21, 0.041, GOLD)
            for a in [-1, 1]:
                b(
                    0.64 + 0.13 * beat + 0.114 * a,
                    1.071,
                    0.979,
                    0.074,
                    0.072,
                    0.039,
                    INK,
                )
            b(1.25, 1.25, 0.965, 0.102, 0.189, 0.035, "d93350")
        return (1.1 + t, 1.71, 4.09 - 0.52 * t), (0.79, 1.36, 0.92)
    if voice:
        return (1.07 - t, 1.83, 5.46 - 0.81 * t), (0, 1.551, 0.36)
    if cue == "stamp":
        return (-1.55 + 0.72 * t, 0.92, 3.81), (-0.93, 0.49, 0.45)
    return (1.26 - 2.57 * t, 2.41 - 0.36 * t, 9.73 - 0.91 * t), (0, 1.38, 0.56)


def schoolyard(s, cue, t, beat, actor, ghost):
    b = s.box
    for x in [-1.49, 1.49]:
        b(x, 0.61, -0.35, 0.12, 1.22, 0.14, INK)
        b(x, 0.31, 0, 0.12, 0.62, 0.12, INK)
    b(0, 0.59, -0.09, 4.08, 0.11, 0.72, "ab5a3a")
    for y in [0.87, 1.13]:
        b(0, y, -0.32, 4.08, 0.21, 0.16, "d87952")
    if cue in ("hide", "drill", "wait"):
        x = -0.93 if cue == "hide" else 0.97
        width = 0.14 + 1.14 * beat if cue == "hide" else 1.26 if cue == "wait" else 0.32
        b(x, 2.15, 1.36, 0.065, 1.49, 0.065, INK)
        for i in range(8):
            a = i * pi / 4
            b(
                x + 0.48 * width * sin(a),
                2.81,
                1.36 + 0.48 * width * cos(a),
                0.73 * width,
                0.124,
                width,
                GOLD if i % 2 else "f4734a",
                yaw=a,
                pitch=0.31,
            )
    paired = cue in ("kit", "apart", "meet", "wait")
    x = 1.65 if cue == "apart" else 1.65 - 0.81 * beat if cue == "meet" else 0.94
    actor(
        -x,
        0.87,
        0.23,
        smile=paired,
        wave=2.11 + 0.22 * sin(t * 14) if cue == "wait" else 0,
        walk=beat * 2 * pi if cue == "meet" else 0,
    )
    if paired:
        actor(
            x + 1.97 * (1 - beat) if cue == "wait" else x,
            0.83,
            -0.21,
            "kit",
            smile=True,
            walk=beat * 4 * pi if cue in ("meet", "wait") else 0,
        )
    if cue in ("speak", "point", "hide", "bench", "hear"):
        lift = (
            -2.49 * beat if cue == "hide" else -2.49 * (1 - beat) if cue in ("hear", "speak") else 0
        )
        ghost(0.81, 0.85, -0.26, wave=1.36 + 0.28 * sin(t * 19), lift=lift, point=True)
    if cue == "kit":
        ghost(1.96, -0.61, -0.38, "kit", reach=1.57)
    dist = 9.64 + 1.7 * x if paired else 10.5
    return (-1.21 + 2.31 * t, 2.06, dist - 1.21 * t), (0, 1.31, 0.61)


def counter(s, place, cue, t, beat, clock, pair, actor):
    """Reusable shopfront, counter and close-ups on small props."""
    b = s.box
    for x in [-1.18, 1.18]:
        b(x, 0.47, 1.41, 0.19, 0.94, 0.73, "723d33")
    b(0, 0.94, 1.41, 3.37, 0.15, 0.98, "b37549")
    if place == "library":
        for j in range(-2, 3):
            b(2.13 * j, 2.47, -1.17, 0.11, 4.91, 0.36, "8a5736")
        for k in range(6):
            b(0, 0.53 + 0.84 * k, -1.17, 8.61, 0.12, 0.41, "ac6c43")
            for j in range(-16, 16):
                h = 0.42 + 0.095 * ((3 * j + k) % 4)
                b(
                    (j + 0.5) * 0.266,
                    0.59 + 0.84 * k + h * 0.5,
                    -1.19,
                    0.241,
                    h,
                    0.33,
                    ("304d66", "e38732", "69a998", "ac4453")[(j + 3 * k) % 4],
                )
        if cue == "end":
            b(0, 1.32, 1.49, 0.74, 0.62, 0.65, "388f7b")
            b(0, 1.641, 1.49, 0.41, 0.036, 0.105, INK)
        elif cue == "vote":
            for j in range(12):
                b(
                    0.86 * beat * sin(j * 1.16),
                    1.05 + 0.03 * j,
                    1.51 + 0.19 * cos(j),
                    0.32,
                    0.035,
                    0.221,
                    CREAM,
                    yaw=j * beat,
                )
        elif cue in ("card", "print"):
            b(0, 1.33, 1.39, 0.72, 0.56, 0.053, CREAM)
            b(0, 1.34, 1.43, 0.16, 0.22, 0.051, "90418d")
        else:
            for i, c in enumerate(["416854", CREAM, "416854"]):
                b(
                    0.72 - 0.98 * beat if cue == "book" else 0,
                    1.044 + i * 0.102,
                    1.47,
                    1.03,
                    0.059 if i != 1 else 0.149,
                    0.78,
                    c,
                )
            b(
                0.72 - 0.98 * beat if cue == "book" else 0,
                1.286,
                1.47,
                0.25,
                0.03,
                0.25,
                GOLD,
            )
    elif place == "cinema":
        b(0, 2.54, -0.97, 6.12, 4.65, 0.19, INK)
        b(0, 2.54, -0.84, 5.63, 4.22, 0.19, "b8dec8", glow=0.95)
        for i in range(4):
            for side in [-1, 1]:
                x = 2.93 - 0.41 * i
                if cue == "enter":
                    x -= 1.33 * (1 - beat)
                b(
                    side * x,
                    2.51,
                    -0.5,
                    0.52,
                    5,
                    0.5,
                    "a11e32" if i % 2 else "c93245",
                    0.19,
                )
        if cue in ("switch", "end"):
            b(0, 1.26, 1.5, 0.51, 0.49, 0.16, "36466f")
            b(0, 1.26, 1.63, 0.29, 0.38, 0.17, "81df51", pitch=0.93 * beat - 0.46)
        else:
            b(0, 1.42, 1.5, 0.8, 0.8, 0.25, "424454", 0.115, roll=clock)
            for i in range(6):
                a = clock + i * pi / 3
                b(
                    0.24 * sin(a),
                    1.42 + 0.24 * cos(a),
                    1.63,
                    0.13,
                    0.13,
                    0.061,
                    CREAM,
                    roll=-a,
                )
    else:
        for x in [-0.75, 0.75] if pair else [0.54]:
            if pair and x > 0 and cue == "cakes":
                x += 1.82 * (1 - beat)
            b(x, 1.22, 1.42, 0.81, 0.411, 0.75, "e69e4f", 0.16)
            b(x, 1.47, 1.42, 0.84, 0.116, 0.79, CREAM)
            for j in range(5):
                b(
                    x + 0.29 * sin(j * 1.26),
                    1.559,
                    1.42 + 0.27 * cos(j * 1.26),
                    0.107,
                    0.085,
                    0.108,
                    GOLD,
                )
        if cue in ("coin", "pay", "friends", "save"):
            b(
                -0.71 + 0.68 * beat,
                1.24 + (1 - beat if cue == "coin" else 0),
                1.57,
                0.32,
                0.32,
                0.083,
                GOLD,
                0.04,
                yaw=beat * pi * 2,
                glow=0.69,
            )
        if cue in ("change", "glimpse", "flour"):
            b(-0.55, 1.49, 1.37, 0.39, 0.86, 0.036, CREAM)
            b(-0.55, 1.31, 1.42, 0.22, 0.22, 0.052, GOLD, glow=1)
    actor(
        -0.83 if pair else -0.36,
        0.32,
        0.21,
        smile=cue in ("offer", "save", "end", "flour"),
        gaze=0.28 * sin(t * 5),
        reach=1.36 * beat,
    )
    if pair:
        actor(
            0.86 + 1.82 * (1 - beat) if cue == "cakes" else 0.86,
            0.32,
            -0.36,
            "kit",
            smile=True,
            reach=1.44 * (1 - beat),
        )
    if cue in ("print", "switch", "vote", "pay", "glimpse", "card", "date"):
        return (-1.1 + 1.7 * t, 2.94, 5.17 - 0.68 * t), (0, 1.4, 1.42)
    return (1.76 - 2.8 * t, 2.34, 9.66 - 1.21 * t if pair else 7.5 - 0.96 * t), (
        0,
        1.34,
        0.54,
    )


def stage(shot, t, sec):
    s = Set()
    cue = shot.get("cue", "").removeprefix("scene_")
    place = shot.get("location", "")
    # Expansion beats continue the preceding action from a new angle.
    detail = cue == "detail" and bool(shot.get("detail_of"))
    progress = t
    if detail:
        cue = shot["detail_of"]
        t = 0.91 + t * 0.09
    cast = shot["characters"] or ["lea"]
    n = int(shot["id"])
    beat = t * t * (3 - 2 * t)
    clock = sec + n * 1.13
    door(s, 0.43 * beat if cue == "meet" and place != "school" else 0)

    def actor(x, z, yaw, who="lea", **kw):
        kid(s, who, x, z, yaw, clock, **kw)

    def ghost(*args, **kw):
        actor(*args, shadow=True, **kw)

    if place == "school" and cue in (
        "point",
        "hide",
        "drill",
        "speak",
        "bench",
        "hear",
        "kit",
        "apart",
        "meet",
        "wait",
    ):
        eye, aim = schoolyard(s, cue, t, beat, actor, ghost)
    elif place in ("shops", "library", "cinema"):
        eye, aim = counter(s, place, cue, t, beat, clock, len(cast) > 1, actor)
    elif cue in (
        "dial",
        "zero",
        "hide",
        "gone",
        "button",
        "off",
        "roll",
        "key",
        "ask",
        "press",
    ):
        eye, aim = lunch(s, cue, t, beat, clock, actor)
    elif cue in (
        "voice",
        "lie",
        "yes",
        "late",
        "cut",
        "stamp",
        "clap",
        "march",
        "medal",
        "plan",
    ):
        eye, aim = parade(s, cue, t, beat, clock, actor)
    elif cue == "point":
        actor(-0.99, 0.77, 0.19, tilt=0.14 * beat, gaze=0.43 * beat)
        ghost(0.61, 0.74, 0.41, wave=1.65 + 0.31 * min(1, t * 6), point=True, tilt=-0.12)
        eye, aim = (
            (1.17 - 1.95 * t, 1.59 - 0.58 * t, 9.56 - 0.56 * beat),
            (0.12, 1.07, 0.7),
        )
    elif cue == "house":
        actor(-0.84, 1.67, pi - 0.25)
        ghost(0.65, 1.46, pi, reach=1.84)
        eye, aim = (
            (-2 + 2.4 * t, 3.11 + 0.74 * t, 18.9 - 1.61 * beat),
            (0, 2.35 + 0.27 * beat, -2),
        )
    elif cue == "door":
        eye, aim = (0.5 - 0.54 * t, 1.02 + t, 5.69 - 2 * t), (0, 1.45 + 0.27 * t, -2)
    elif cue == "step":
        actor(-0.95 - 0.51 * beat, 0.34, -0.19, walk=beat * pi * 2, gaze=0.55)
        ghost(0.72, 0.34, 0.41, wave=1.96, point=True, tilt=-0.12)
        eye, aim = (
            (-0.51 + 0.85 * t, 2.6 - 0.4 * t, 9.54),
            (0.09 - 0.12 * beat, 1.18, 0),
        )
    elif cue == "knock":
        tap = max(math.exp(-(((sec - k) * 16) ** 2)) for k in (0.25, 0.45, 1.0))
        ghost(
            -0.67,
            -1.32,
            2.63,
            reach=2.29 - 0.71 * tap,
            tilt=0.12 * beat,
            gaze=-0.68 * beat,
        )
        eye, aim = (2.93 - 0.54 * t, 1.86, 2.38 + 0.34 * t), (-0.41, 1.47, -1.49)
    elif cue in ("listen", "twin"):
        actor(
            -0.33,
            -1.35,
            0.33,
            tilt=-0.37 * (1 - beat) if cue == "listen" else 0.11,
            wave=(2.19 + 0.35 * sin(sec * 8)) * min(1, t * 3) if cue == "twin" else 0,
            smile=cue == "twin" and beat > 0.38,
            gaze=0.21 * sin(sec * 3),
            talk=0.064 * abs(sin(11 * sec)),
        )
        eye, aim = (
            (
                0.54 - 1.01 * beat,
                1.74 + 0.16 * t,
                2.69 - 0.86 * t if cue == "listen" else 3.47 + 0.53 * t,
            ),
            (-0.33 if cue == "listen" else -0.058, 1.69, -1.25),
        )
    elif cue == "wave":
        ghost(
            0.34,
            -1.23,
            -0.21,
            who="nell",
            wave=2.19 + 0.34 * sin(sec * 8),
            tilt=0.14,
            lift=-2.5 * max(0, 1 - 3 * t) ** 2,
        )
        eye, aim = (-1 + t, 1.19, 4.72 - 0.72 * t), (0.46, 1.46, -1.2)
    elif cue == "meet":
        for side in [-1, 1]:
            ghost(
                side * (1.19 - 0.49 * beat),
                -0.29,
                -side * 1.54,
                who="nell" if side > 0 else "lea",
                reach=1.58 * min(1, t * 2),
                walk=beat * pi,
            )
        eye, aim = (1.71 - 2 * t, 1.44 + 0.21 * t, 7.8 - 1.55 * t), (0, 1.29, -0.6)
    elif cue == "reunion":
        for side in [-1, 1]:
            turn = min(1, max(0, t - 0.56) * 4)
            actor(
                side * (0.90 - 0.09 * beat),
                -0.59 - 0.89 * turn,
                -side * (0.56 - 0.5 * beat + 2.97 * turn),
                who="nell" if side > 0 else "lea",
                tilt=side * 0.093,
                smile=True,
                wave=(1.99 + 0.29 * sin(sec * 7)) * (1 - turn) if side > 0 else 0,
                walk=turn * 2 * pi,
                reach=turn * (2.11 - 0.44 * math.exp(-(((t - 0.86) * 20) ** 2))),
            )
        eye, aim = (
            (-0.31 + 0.81 * t, 1.31 + 0.68 * t, 7.35 + 0.86 * beat),
            (0.19, 1.2, -0.41),
        )
    else:
        pair = len(cast) > 1
        close = "close" in shot.get("framing", "").lower()
        for i, who in enumerate(cast[:2]):
            x = 1.61 * i - 0.804 if pair else 0.0
            actor(
                x,
                1 - 0.64 * beat,
                -x * 0.59 + 0.09 * sin(sec * 2),
                who=who,
                walk=beat * 2 * pi,
                tilt=0.088 * sin(3 * sec),
                smile=n % 3 == 1,
                wave=(0.79 + 0.52 * sin(sec * 4)) if i else 0,
                talk=0.067 * abs(sin(12 * sec)),
            )
        side = (-1) ** (n + shot.get("revision", 0))
        dist = 8.6 if pair else 4.77 if close else 7.44
        eye, aim = (
            (
                side * (1.9 - 1.68 * t),
                1.45 + (n % 4) * 0.48 - 0.37 * t,
                dist - 1.22 * t,
            ),
            (0, 1.58 if close else 1.21, 0.74),
        )
    for i in range(21):
        # Dust motes at the threshold catch the last sunlight.
        a = clock * 0.31 + i * 2.4
        s.box(
            2.33 * sin(a),
            1.95 + 1.91 * sin(a * 0.82),
            -0.63 + 0.61 * cos(a),
            0.024,
            0.024,
            0.024,
            "ffdd82",
            glow=1,
        )
    if detail:
        side = -1 if n % 2 else 1
        eye = (
            eye[0] + side * (1.4 - progress),
            eye[1] + 0.68,
            eye[2] + 0.73 * progress,
        )
    if shot.get("revision", 0):
        offset = (1 if shot["revision"] % 2 else -1) * 0.13
        eye = (eye[0] + (eye[2] - aim[2]) * offset, eye[1] + 0.36, eye[2] + 0.27)
    return s.data(), eye, aim


def view(eye, aim):
    z = np.subtract(eye, aim)
    z = z / np.linalg.norm(z)
    x = np.cross([0, 1, 0], z)
    x /= np.linalg.norm(x)
    r = np.array([x, np.cross(z, x), z])
    v = np.eye(4)
    v[:3, :3] = r
    v[:3, 3] = -r @ eye
    return v


PALETTES = {
    "block": ("6299da", "ffdbb1", "fffafa", 0.21),
    "toy": ("496bca", "fdb88f", "ffdee3", 0.58),
    "cartoon": ("13aeea", "ffe2b6", "ffffff", 0.06),
    "cozy": ("754479", "fa8a6c", "e4bfb9", 0.81),
    "dark": ("262454", "ac75ca", "7573af", 1.17),
    "retro": ("7748a8", "ff9b99", "f8b1ed", 0.51),
    "storybook": ("88c6c4", "ffead0", "fff0ce", 0.12),
}


class Renderer:
    def __init__(self, width, height):
        opts = {"backend": "egl"} if sys.platform.startswith("linux") else {}
        ctx = self.ctx = gl.create_standalone_context(require=330, **opts)
        self.surface = ctx.simple_framebuffer((width, height), components=3, samples=4)
        self.resolve = ctx.simple_framebuffer((width, height), components=3)
        depth = ctx.depth_texture((1536, 1536))
        depth.repeat_x = depth.repeat_y = False
        depth.use(0)
        self.shadow = ctx.framebuffer(depth_attachment=depth)
        self.sky = ctx.program(vertex_shader=SKY, fragment_shader=GRADIENT)
        self.screen = ctx.vertex_array(self.sky, [])
        self.prog = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.depth = ctx.program(vertex_shader=VERT, fragment_shader="#version 330\nvoid main(){}")
        verts, idx = _mesh()
        mesh = ctx.buffer(verts)
        self.instances = ctx.buffer(reserve=4096 * 96, dynamic=True)
        layout = [
            (mesh, "3f 3f", "corner", "normal"),
            (self.instances, "16f 4f 4f /i", "model", "dimensions", "paint"),
        ]
        ibo = ctx.buffer(idx)
        self.plain = ctx.vertex_array(self.depth, layout, ibo, skip_errors=True)
        self.full = ctx.vertex_array(self.prog, layout, ibo)
        self.proj = np.array(
            [
                [2.1 * height / width, 0, 0, 0],
                [0, 2.1, 0, 0],
                [0, 0, -1.002, -0.1],
                [0, 0, -1, 0],
            ]
        )
        sun = (-6, 9, 4)
        light = np.diag([0.1, 0.1, -0.04, 1]) @ view(sun, (0, 0, 0))
        light[2, 3] -= 0.46
        self.depth["vp"].write(light.T.astype("f4").tobytes())
        self.prog["lightVP"].write(light.T.astype("f4").tobytes())
        self.prog["sun"].value = sun
        self.prog["depth"].value = 0
        self.instances.write(landscape())

    def frame(self, shot, t, sec, style):
        dynamic, eye, aim = stage(shot, t, sec)
        self.instances.write(dynamic, offset=landscape().nbytes)
        total = len(landscape()) + len(dynamic)
        self.shadow.use()
        self.shadow.clear(depth=1)
        self.ctx.enable(gl.DEPTH_TEST)
        self.plain.render(instances=total)
        self.surface.use()
        self.surface.clear(depth=1)
        top, horizon, grade, intensity = PALETTES[style]
        self.sky["top"].value = rgb(top)
        self.sky["horizon"].value = self.prog["horizon"].value = rgb(horizon)
        self.screen.render(vertices=3)
        self.prog["intensity"].value = intensity
        self.prog["grade"].value = rgb(grade)
        self.prog["eye"].value = eye
        self.prog["vp"].write((self.proj @ view(eye, aim)).T.astype("f4").tobytes())
        self.full.render(instances=total)
        self.ctx.copy_framebuffer(self.resolve, self.surface)
        return self.resolve.read(components=3, alignment=1)


@functools.lru_cache(1)
def renderer(width, height):
    return Renderer(width, height)


def render(shots, characters, locations, style, width, height, fps, output):
    ff = shutil.which("ffmpeg")
    if not ff:
        raise RuntimeError("Install FFmpeg with libx264 for local 3D rendering.")
    try:
        engine = renderer(width, height)
    except Exception as exc:
        raise RuntimeError(f"3D needs OpenGL 3.3 (EGL on Linux): {exc}") from exc
    command = [
        ff,
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
        "-vf",
        "vflip",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as writer:
        start = 0
        for shot in shots:
            stop = round(shot["end"] * fps)
            for frame in range(start, stop):
                u = (frame - start) / max(1, stop - start - 1)
                writer.stdin.write(engine.frame(shot, u, (frame - start) / fps, style))
            start = stop
    if writer.returncode:
        raise RuntimeError("FFmpeg could not encode the local 3D shots.")
