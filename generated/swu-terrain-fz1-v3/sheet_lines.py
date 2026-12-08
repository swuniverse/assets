"""Remove isolated uniform neutral separator lines from keyed cell borders."""
import subprocess


def clean_pixels(source, width, height):
    assert len(source) == width * height * 4
    candidates = []
    for x in [*range(12), *range(width-12, width)]:
        opaque = [(y, source[(y*width+x)*4:(y*width+x)*4+3])
                  for y in range(height) if source[(y*width+x)*4+3] > 0]
        solid = [y for y in range(height) if source[(y*width+x)*4+3] > 128]
        if not solid or len(solid) < height*.75:
            continue
        colors = [color for _, color in opaque]
        if any(max(color)-min(color) > 20 or min(color) < 80 for color in colors):
            continue
        if any(max(color[channel] for color in colors)-min(color[channel] for color in colors) > 20 for channel in range(3)):
            continue
        candidates.append(x)
    groups = []
    for x in candidates:
        if groups and x == groups[-1][-1]+1:
            groups[-1].append(x)
        else:
            groups.append([x])
    columns = []
    for group in groups:
        inside = group[-1]+1 if group[0] < 12 else group[0]-1
        # A line attached to a hull or clipped appendage must remain visible to
        # the clipping guard. Only a separate border component may be removed.
        if any(source[(y*width+inside)*4+3] for y in range(height)):
            continue
        columns.extend(group)
    result = bytearray(source)
    removed = 0
    for x in columns:
        for y in range(height):
            offset = (y*width+x)*4
            removed += result[offset+3] > 0
            result[offset:offset+4] = bytes(4)
    specks = []
    for x in [*range(12), *range(width-12, width)]:
        for y in range(height):
            offset = (y*width+x)*4
            color = source[offset:offset+3]
            if not result[offset+3] or min(color) < 80 or max(color)-min(color) > 20:
                continue
            neighbours = [source[(ny*width+nx)*4+3]
                          for ny in range(max(0,y-1), min(height,y+2))
                          for nx in range(max(0,x-1), min(width,x+2)) if (nx,ny) != (x,y)]
            if any(neighbours):
                continue
            result[offset:offset+4] = bytes(4)
            specks.append([x,y])
            removed += 1
    return bytes(result), {"method": "isolated-uniform-neutral-lines-and-single-pixels-in-cell-border", "removedPixels": removed, "columns": columns, "singlePixels": specks}


def clean_file(file):
    width, height = map(int, subprocess.check_output(["magick", str(file), "-format", "%w %h", "info:"], text=True).split())
    source = subprocess.check_output(["magick", str(file), "-depth", "8", "rgba:-"])
    result, evidence = clean_pixels(source, width, height)
    if evidence["removedPixels"]:
        subprocess.run(["magick", "-size", f"{width}x{height}", "-depth", "8", "rgba:-", "-define", "png:color-type=6", str(file)], input=result, check=True, capture_output=True)
    return evidence
