| Correctness contract for serialization | Byte round-trip, NOT Python-float equality | f32 storage makes `-0.2` read back as `-0.2000000029…`; bytes are the promise, floats aren't |
