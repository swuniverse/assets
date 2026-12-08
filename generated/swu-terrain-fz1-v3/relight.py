"""Keep day geometry while deriving night brightness and lamps from the AI reference."""
import statistics
import subprocess


def relight(day_file, night_file, dimension):
    day = subprocess.check_output(["magick", str(day_file), "-depth", "8", "rgba:-"])
    night = subprocess.check_output(["magick", str(night_file), "-depth", "8", "rgba:-"])
    assert len(day) == len(night) == dimension*dimension*4
    ratios = []
    intersection, union = 0, 0
    for offset in range(0, len(day), 4):
        dr,dg,db,da = day[offset:offset+4]
        nr,ng,nb,na = night[offset:offset+4]
        intersection += da > 128 and na > 128
        union += da > 128 or na > 128
        dl = .2126*dr + .7152*dg + .0722*db
        nl = .2126*nr + .7152*ng + .0722*nb
        if da > 240 and na > 240 and 70 < dl < 230 and nl < dl*1.15:
            ratios.append(nl/dl)
    source_iou = intersection/union if union else 0
    # The FZ1 night style uses restrained neutral-blue light, not saturated
    # blue repainting of pale steel. Keep the source material hues intact.
    scale = max(.50, min(.70, statistics.median(ratios) if ratios else .55))
    gains = (.90*scale, scale, 1.15*scale)
    result = bytearray(len(day))
    lights = 0
    for offset in range(0, len(day), 4):
        dr,dg,db,da = day[offset:offset+4]
        if not da:
            continue
        nr,ng,nb,na = night[offset:offset+4]
        dl = .2126*dr + .7152*dg + .0722*db
        ambient = max(0, 1-dl/80)
        channels = [min(255, round(value*gain + lift*ambient))
                    for value,gain,lift in zip((dr,dg,db), gains, (12,15,22))]
        nl = .2126*nr + .7152*ng + .0722*nb
        # Model lamps may illuminate existing dark recesses, but cannot create
        # a new roof, hull, rail or window outside the day's geometry.
        if da > 240 and na > 240 and dl < 130 and nl > max(35, dl*1.1) and max(nr,ng,nb) > 150 and max(nr,ng,nb)-min(nr,ng,nb) > 40:
            channels = [nr,ng,nb]
            lights += 1
        result[offset:offset+4] = bytes([*channels, da])
    subprocess.run(["magick", "-size", f"{dimension}x{dimension}", "-depth", "8", "rgba:-",
                    "-define", "png:color-type=6", str(night_file)], input=result, check=True, capture_output=True)
    assert day[3::4] == result[3::4], "Night geometry must equal day alpha byte-for-byte"
    return {"method": "day-geometry-with-model-night-brightness-and-lamps", "rawNightSilhouetteIoU": source_iou,
            "sourceMetricStage": f"aligned-keyed-resized-{dimension}px-before-relighting",
            "nightBrightnessScale": round(scale,4), "nightChannelGains": [round(gain,4) for gain in gains],
            "ambientShadowLift": [12,15,22], "modelLampPixels": lights, "dayNightAlphaIdentical": True}
