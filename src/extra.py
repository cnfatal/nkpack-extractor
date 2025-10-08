import os
import struct
import zlib
from io import BufferedIOBase


def read_string(data: BufferedIOBase, encoding: str = "utf-8") -> str:
    size = read_int32(data)
    raw = data.read(size)
    return raw.decode(encoding, errors="ignore")


def read_int32(data: BufferedIOBase) -> int:
    """
    read a little-endian signed 32-bit integer from the file-like object
    """
    return struct.unpack("<I", data.read(4))[0]


def extract_nkpack(r: BufferedIOBase, dir: str | None = None, log=print) -> None:
    dir = dir or "."
    magic = read_string(r)
    if magic != "NKNOEVL PACKAGE":
        raise ValueError("Not a nkpack file.")
    r.seek(-4, os.SEEK_END)
    info_off = read_int32(r) ^ 0xFFFFFFFF
    r.seek(info_off, os.SEEK_SET)
    package_name = read_string(r)
    log(f"package: {package_name}")
    out_path = os.path.join(dir, package_name)
    files = read_int32(r)
    headers = []
    for i in range(files):
        name = read_string(r)
        offset = read_int32(r) ^ 0xFFFFFFFF
        xsize = read_int32(r)
        size = read_int32(r) ^ 0xFFFFFFFF
        header = (name, offset, size, xsize)
        log(
            f"找到文件元数据: file: {name}, offset: {offset}, size: {size}, xsize: {xsize}"
        )
        headers.append(header)
    for name, offset, size, xsize in headers:
        log(f"正在提取: {name} ...")
        r.seek(offset, os.SEEK_SET)
        raw = r.read(size)
        data = zlib.decompress(raw)
        out_path = os.path.join(dir, name)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(data)
        log(f"提取完成: {name}, 大小: {len(data)} bytes, 输出路径: {out_path}")
