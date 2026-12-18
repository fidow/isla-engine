"""Compara inflatePixels con zlib. Opcional: --header build/isla-windows-x64/recursos.hpp."""
import argparse
import os
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[1]

DRIVER = r'''
#include "engine/core/inflate.hpp"
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <span>
#include <vector>

int main(){
    using Byte=unsigned char;
    std::ifstream in("cases.bin",std::ios::binary);
    auto read=[&](Byte* p,size_t n){
        if(n)in.read(reinterpret_cast<char*>(p),n);
    };
    for(unsigned index=0;in.peek()!=EOF;++index){
        Byte header[9]{};
        read(header,sizeof header);
        auto size=[&](int i){
            unsigned n=0;
            for(int j=3;j>=0;--j)n=n*256+header[i+j];
            return n;
        };
        size_t count=size(4);
        constexpr size_t guard=32;
        constexpr Byte mark=0xa7;
        std::vector<Byte> packed(size(0)),buffer(count+2*guard,mark),expected(header[8]?count:0);
        read(packed.data(),packed.size());
        read(expected.data(),expected.size());
        if(!in)return 2;
        auto output=std::span<Byte>(buffer).subspan(guard,count);
        static_assert(noexcept(isla::inflatePixels(std::span<const Byte>{},output)));
        bool ok=isla::inflatePixels(packed,output);
        for(size_t i=0;i<guard;++i)if(buffer[i]!=mark||buffer[guard+count+i]!=mark){
            std::printf("%u escritura fuera del destino\n",index);return 1;
        }
        if(ok!=bool(header[8])){
            std::printf("%u resultado inesperado %d\n",index,int(ok));return 1;
        }
        if(ok){
            auto mismatch=std::mismatch(expected.begin(),expected.end(),output.begin());
            if(mismatch.first!=expected.end()){
                std::printf("%u diferencia en byte %zu\n",index,size_t(mismatch.first-expected.begin()));return 1;
            }
        }
    }
    return in.eof()?0:2;
}
'''


def build(folder):
    (folder/'check.cpp').write_text(DRIVER, encoding='utf8')
    binary = folder/('check.exe' if os.name == 'nt' else 'check')
    cl = ['cl', '/nologo', '/std:c++20', '/O2', '/EHsc', '/utf-8', f'/I{ROOT}', 'check.cpp']
    if shutil.which('cl'):
        cmd = cl
    elif shutil.which('g++'):
        cmd = ['g++', '-std=c++20', '-O2', '-I', str(ROOT), 'check.cpp', '-o', binary.name]
    elif os.name == 'nt':
        finder = Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio/Installer/vswhere.exe'
        vs = subprocess.check_output([finder, '-latest', '-products', '*', '-requires',
                                      'Microsoft.VisualStudio.Component.VC.Tools.x86.x64',
                                      '-property', 'installationPath', '-utf8'], encoding='utf8').strip()
        if not vs:
            raise RuntimeError('No se encontró MSVC con herramientas x64')
        setup = Path(vs)/'VC/Auxiliary/Build/vcvars64.bat'
        (folder/'build.cmd').write_text(f'@call "{setup}" >nul && {subprocess.list2cmdline(cl)}\n')
        cmd = ['cmd.exe', '/d', '/c', 'build.cmd']
    else:
        raise RuntimeError('Se necesita g++ o MSVC')
    subprocess.run(cmd, check=True, cwd=folder)
    return binary


def fixed_copy(prefix, distance_code, extra, length_code=257):
    # Bloque sin compresión seguido de una sola copia con códigos fijos.
    # Los códigos Huffman se transmiten desde el bit alto, los extras al revés.
    size = len(prefix)
    stored = struct.pack('<BHH', 0, size, size ^ 65535) + prefix
    symbol = f'{length_code-256:07b}' if length_code < 280 else f'{length_code-280+192:08b}'
    bits = '110' + symbol + f'{distance_code:05b}' + extra[::-1] + '0000000'
    return stored + int(bits[::-1], 2).to_bytes((len(bits)+7)//8, 'little')


def wrap(raw, plain):
    return b'\x78\x01' + raw + struct.pack('>I', zlib.adler32(plain))


def samples(add):
    rng = random.Random(38)
    raw = bytes(range(16))*16384
    fixed = zlib.compressobj(strategy=zlib.Z_FIXED)
    for name, stream, kind in [
        ('stored', zlib.compress(rng.randbytes(150000), 0), 0),
        ('fixed', fixed.compress(raw)+fixed.flush(), 1),
        ('dynamic', zlib.compress(raw, 9), 2),
    ]:
        assert ((stream[2] >> 1) & 3) == kind
        plain = zlib.decompress(stream)
        add(name, stream, len(plain), plain)
        add(name+' corto', stream, len(plain)-1)
        add(name+' largo', stream, len(plain)+1)
        add(name+' sin final', stream[:-1], len(plain))
        add(name+' con cola', stream+b'\x00', len(plain))
        add(name+' adler', stream[:-1]+bytes([stream[-1]^1]), len(plain))
    for n in (0, 1, 2, 3, 15, 257, 258, 259, 32767, 32768, 65535, 65536):
        data = rng.randbytes(n)
        add(f'aleatorio {n}', zlib.compress(data), n, data)
    compressed = zlib.compress(bytes(range(32))*19)
    for i in range(len(compressed)):
        add(f'truncado {i}', compressed[:i], 608)
    add('cabecera', b'\x78\x00'+compressed[2:], 608)
    add('dos flujos', compressed*2, 608)
    dictionary = zlib.compressobj(zdict=raw[:64])
    add('diccionario', dictionary.compress(raw)+dictionary.flush(), len(raw))
    for name, invalid in [
        ('tipo reservado', b'\x07'),
        ('LEN y NLEN', b'\x01\x00\x00\xff\xfe'),
        ('árbol sobresuscrito', b'\x05\x00\x92\x04'),
        ('sin prefijo', fixed_copy(b'', 0, '')),
        ('distancia excesiva', fixed_copy(b'x', 1, '')),
        ('distancia reservada', fixed_copy(b'x', 30, '')),
        ('longitud reservada', fixed_copy(b'x', 0, '', 286)),
    ]:
        stream = wrap(invalid, b'xxxx')
        try:
            zlib.decompress(stream)
        except zlib.error:
            add(name, stream, 4)
        else:
            raise AssertionError(name)
    for size, code, extra in [(1, 0, ''), (2, 1, ''), (32768, 29, '1'*13)]:
        prefix = rng.randbytes(size)
        plain = prefix+(prefix*3)[:3]
        stream = wrap(fixed_copy(prefix, code, extra), plain)
        assert zlib.decompress(stream) == plain
        add(f'distancia {size}', stream, len(plain), plain)


def header_case(path, add):
    source = path.read_bytes()
    marker = b'inline constexpr unsigned char packedPixels[]={'
    if source.count(marker) != 1:
        raise ValueError(f'{path} debe contener una única tabla packedPixels')
    start = source.index(marker)+len(marker)
    data = source[start:source.index(b'\n};', start)].strip()
    if not data.endswith(b','):
        raise ValueError('Falta el último separador de packedPixels')
    packed = bytearray()
    for line in data.splitlines():
        packed.extend(map(int, line.strip().removesuffix(b',').split(b',')))
    plain = zlib.decompress(packed)
    if f'unsigned char pixels[{len(plain)}];'.encode() not in source:
        raise ValueError('El tamaño de PixelStore no coincide con el contenido descomprimido')
    # La comparación del búfer completo incluye cada bloque. Exigir además que
    # los punteros del generador particionen el destino sin huecos ni solapes.
    block = re.compile(
        rb'inline constexpr const Byte\* (\w+)Data=::isla::art::store\.pixels\+(\d+);\s*'
        rb'(?:inline constexpr Bitmap \1\{(\d+),(\d+),\1Data,([^}]+)\};)?')
    offset = total = tables = 0
    sizes = {}
    for match in block.finditer(source):
        name, start, width, height, fields = match.groups()
        if width is None:
            if not name.endswith(b'Ega'):
                raise ValueError(f'Tabla desconocida {name!r}')
            tables += 1
            size = 256
        else:
            size = int(width)*int(height)*(3 if fields.endswith(b',true') else 1)
            total += 1
        # Bitmap reutiliza el desplazamiento si los bytes son idénticos.
        if sizes.get(int(start)) == size:
            continue
        if int(start) != offset or not size or offset+size > len(plain):
            raise ValueError(f'Bloque incorrecto para {name.decode()} en {int(start)}, se esperaba {offset}')
        sizes[offset] = size
        offset += size
    if not total or total+tables != source.count(b'=::isla::art::store.pixels+') or offset != len(plain):
        raise ValueError(f'Índice incompleto: {total} imágenes cubren {offset} de {len(plain)} bytes')
    add('packedPixels', packed, len(plain), plain)
    print(f'{path}: {total} imágenes, {tables} tablas EGA, {len(sizes)} bloques, {len(packed)} bytes comprimidos, {len(plain)} bytes de píxeles')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--header', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        binary = build(folder)
        names = []
        with (folder/'cases.bin').open('wb') as cases:
            def add(name, stream, size, expected=None):
                names.append(name)
                cases.write(struct.pack('<IIB', len(stream), size, expected is not None))
                cases.write(stream)
                if expected is not None:
                    assert size == len(expected)
                    cases.write(expected)
            samples(add)
            if args.header:
                header_case(args.header, add)
        result = subprocess.run([binary], cwd=folder, stdout=subprocess.PIPE, text=True, timeout=90)
        if result.returncode:
            index, _, detail = result.stdout.partition(' ')
            if index.isdigit():
                raise AssertionError(f'{names[int(index)]}: {detail.strip()}')
            result.check_returncode()
        print(f'OK: {len(names)} casos de inflatePixels')


if __name__ == '__main__':
    main()
