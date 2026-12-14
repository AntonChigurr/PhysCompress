"""PC raw v1 and historical recovery. No compression in the reference serialization."""
import struct
from physcompress.atlas.windows42 import frame

ITEM=struct.Struct("<IIIQ4HI")


def serialize(events,meta):
    payload=bytearray()
    native=0
    for e in events:
        words=e.native
        native+=len(words)
        payload.extend(ITEM.pack(e.entry,e.run,e.lumi,e.number,*e.counts,len(e.auxiliary)))
        payload.extend(e.auxiliary)
        payload.extend(words)
    return native,frame(dict(meta,method="raw-v1"),payload)


def accounting(source,native,raw,size):
    if not (size>0 and raw>=native>=0):
        raise ValueError("Invalid accounting")
    return dict(source_bytes=source,native_bytes=native,raw_bytes=raw,complete_bytes=size,
                saved_bytes=raw-size,ratio=raw/size,reduction_pct=100*(1-size/raw))
