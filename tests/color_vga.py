"""Color de la salida VGA. La paleta interna conserva sus bytes de disco."""

# Los 64 niveles de salida se leyeron en las capturas del original (modo 13h).
_LEVELS = bytes(
    (
        0,
        4,
        8,
        12,
        16,
        20,
        24,
        28,
        32,
        36,
        40,
        44,
        48,
        52,
        56,
        60,
        65,
        69,
        73,
        77,
        81,
        85,
        89,
        93,
        97,
        101,
        105,
        109,
        113,
        117,
        121,
        125,
        130,
        134,
        138,
        142,
        146,
        150,
        154,
        158,
        162,
        166,
        170,
        174,
        178,
        182,
        186,
        190,
        195,
        199,
        203,
        207,
        211,
        215,
        219,
        223,
        227,
        231,
        235,
        239,
        243,
        247,
        251,
        255,
    )
)
_CHANNEL = bytes(level for level in _LEVELS for _ in range(4))


def vga_bytes(hexadecimal):
    return bytes.fromhex(hexadecimal).translate(_CHANNEL)


def vga_int(hexadecimal):
    return int.from_bytes(vga_bytes(hexadecimal), "big")


def vga_image(im):
    if im.mode != "RGB":
        raise ValueError(im.mode)
    return im.point(list(_CHANNEL) * 3)
