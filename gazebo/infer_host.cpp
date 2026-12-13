#include "tiny_runtime.h"
#include "protocol.h"

#include <chrono>
#include <cstdio>
#include <cstring>

int main(int argc, char** argv) {
    unsigned number;
    if (argc != 2 || !parseDecimal(argv[1], std::strlen(argv[1]), number)) {
        std::fprintf(stderr, "Expected one decimal number in 0..255\n");
        return 2;
    }
    char bits[9]{};
    const auto start = std::chrono::steady_clock::now();
    if (!inferBinary(number, bits) || !validBits(bits)) {
        std::fprintf(stderr, "Invalid TinyStories output\n");
        return 3;
    }
    const auto micros = std::chrono::duration_cast<std::chrono::microseconds>(
        std::chrono::steady_clock::now() - start).count();
    std::printf("{\"number\":%u,\"bits\":\"%s\",\"inference_us\":%lld}\n",
                number, bits, static_cast<long long>(micros));
}
