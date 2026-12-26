/* Numbers mixed so well that two different ones hardly ever get the same label. */

static uint64_t scramble(uint64_t h) {
    h ^= h >> 33;
    h *= 0xff51afd7ed558ccdULL;
    h ^= h >> 33;
    h *= 0xc4ceb9fe1a85ec53ULL;
    return h ^ h >> 33;
}

static uint64_t label(whole value) {
    return scramble((uint64_t)value * 0x9E3779B97F4A7C15ULL ^ scramble((uint64_t)(value >> 64) + 1));
}

/* What one possibility with this share adds to an entropy. */
static double bits_of(double share) { return share > 0 ? -share * log2(share) : 0; }
