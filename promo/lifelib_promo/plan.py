import json, soundfile as sf

B = [0, 4.6, 10.6, 18.6, 24.6, 31.6, 38.1, 44.0]
holds, starts = [], []
for i in range(7):
    dur = sf.info(f"n_{i}.wav").duration
    a = B[i] + (0.35 if i == 0 else 0.6)  # narration start (sb)
    end_avail = (B[i + 1] - 0.7) if i < 6 else (B[7] - 1.2)
    need = dur + 0.5 - (end_avail - a)
    holds.append([round(end_avail - 0.05, 3), round(max(0, need), 3)])
    starts.append(a)


def real(sb):
    return sb + sum(h for at, h in holds if at < sb)


json.dump([h for h in holds if h[1] > 0], open("holds.json", "w"))
json.dump([real(a) for a in starts], open("starts.json", "w"))
print(holds)
print([round(real(a), 2) for a in starts])
print("total", 44 + sum(h for _, h in holds))
