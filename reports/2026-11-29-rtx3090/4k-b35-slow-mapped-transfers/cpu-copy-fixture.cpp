#define NOMINMAX
#include <windows.h>
#include <immintrin.h>
#include <intrin.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

using Byte = unsigned char;

__declspec(noinline) void ordinary(Byte* dst, const Byte* src, size_t n) {
    std::memcpy(dst, src, n);
}

__declspec(noinline) void byte_move(Byte* dst, const Byte* src, size_t n) {
    __movsb(dst, src, n);
}

__declspec(noinline) void streamed(Byte* dst, const Byte* src, size_t n) {
    // VMOVNTDQA requires an aligned source. Keep both partial ends exact.
    const size_t prefix = std::min(n, (size_t(0) - reinterpret_cast<uintptr_t>(src)) & size_t(31));
    std::memcpy(dst, src, prefix);
    for (size_t at = prefix; at + 32 <= n; at += 32) {
        const auto value = _mm256_stream_load_si256(reinterpret_cast<const __m256i*>(src + at));
        _mm256_storeu_si256(reinterpret_cast<__m256i*>(dst + at), value);
    }
    const size_t tail = prefix + ((n - prefix) / 32) * 32;
    std::memcpy(dst + tail, src + tail, n - tail);
}

int main() {
    // Identical, locally owned buffers, one cached and one write-combined.
    constexpr size_t capacity = (1 << 20) + 128;
    std::vector<Byte> expected(capacity), out(capacity);
    for (size_t i = 0; i < capacity; ++i) expected[i] = Byte((i * 97 + i / 17) >> 3);
    std::puts("mapping,length,round,ordinary_us,byte_move_us,streamed_us");
    for (bool wc : {false, true}) {
        auto* memory = static_cast<Byte*>(VirtualAlloc(nullptr, capacity, MEM_RESERVE | MEM_COMMIT,
            PAGE_READWRITE | (wc ? PAGE_WRITECOMBINE : 0)));
        if (!memory) return 1;
        std::memcpy(memory, expected.data(), capacity);
        _mm_mfence();
        for (size_t offset : {0u, 3u, 17u, 31u}) {
            for (size_t n : {0u, 1u, 17u, 31u, 32u, 137u, 65536u, 393216u}) {
                std::fill(out.begin(), out.end(), 0xa5);
                streamed(out.data() + 1, memory + offset, n);
                if (out.front() != 0xa5 || out[1+n] != 0xa5 ||
                    std::memcmp(expected.data() + offset, out.data()+1, n)) return 2;
            }
        }
        for (size_t n : {65536u, 393216u}) {
            for (unsigned round = 0; round < 6; ++round) {
                constexpr unsigned order[6][3] = {{0,1,2},{1,2,0},{2,0,1},{2,1,0},{1,0,2},{0,2,1}};
                const std::array<void (*)(Byte*, const Byte*, size_t), 3> copies = {ordinary, byte_move, streamed};
                std::array<double, 3> results{};
                for (unsigned variant : order[round]) {
                    const auto copy = copies[variant];
                    const auto begin = std::chrono::steady_clock::now();
                    for (unsigned r = 0; r < 12; ++r) copy(out.data(), memory, n);
                    const auto end = std::chrono::steady_clock::now();
                    if (std::memcmp(expected.data(), out.data(), n)) return 3;
                    results[variant] = std::chrono::duration<double, std::micro>(end - begin).count() / 12;
                }
                std::printf("%s,%zu,%u,%.3f,%.3f,%.3f\n", wc ? "WC" : "WB", n, round, results[0], results[1], results[2]);
            }
        }
        VirtualFree(memory, 0, MEM_RELEASE);
    }
}
