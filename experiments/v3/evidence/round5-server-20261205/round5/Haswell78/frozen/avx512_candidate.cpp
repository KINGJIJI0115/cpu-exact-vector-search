// Experimental AVX-512 candidate over the existing compact eight-vector tiles.
// Included after compact.cpp; the default library remains AVX2-only.
extern "C" int v3_avx512_supported() {
    return __builtin_cpu_supports("avx512f") && __builtin_cpu_supports("avx512bw");
}

template<int R>
// Fix hot-loop alignment so changes in the baseline dispatch stub do not
// arbitrarily shift the wide inner loops between instruction boundaries.
__attribute__((target("avx512f,avx512bw"), optimize("align-loops=32")))
int v3_dot512(Packed& p, const float* q, int nq, int k, int block,
              float* ds, int* ids) {
    constexpr int pairs = 64;
    std::vector<int> qp(size_t(nq) * pairs), qnorm(nq, 0);
    for (int qi = 0; qi < nq; ++qi) {
        for (int j = 0; j < pairs; ++j) {
            int a = int(q[size_t(qi) * 128 + 2*j]);
            int b = int(q[size_t(qi) * 128 + 2*j + 1]);
            qp[size_t(qi) * pairs + j] = a | (b << 16);
            qnorm[qi] += a*a + b*b;
        }
    }
    std::vector<std::vector<Hit>> heaps(nq);
    for (auto& h : heaps) h.reserve(k);
    for (int ba = 0; ba < p.n; ba += block)
      for (int qa = 0; qa < nq; qa += R)
        for (int b = ba; b < std::min(ba + block, p.n); b += 16) {
            __m512i acc[R];
            const int* qs[R];
            for (int r = 0; r < R; ++r) {
                acc[r] = _mm512_setzero_si512();
                qs[r] = qp.data() + size_t(std::min(qa+r, nq-1)) * pairs;
            }
            const unsigned char* low = p.bytes.data() + size_t(b/8)*1024;
            const bool have_high = b + 8 < p.n;
            // Each half is a pre-existing eight-vector tile. No new index or
            // floating-point copy is allocated for this candidate.
            #pragma GCC unroll 8
            for (int j = 0; j < pairs; ++j) {
                __m128i lo = _mm_loadu_si128(reinterpret_cast<const __m128i*>(low+j*16));
                __m128i hi = have_high ? _mm_loadu_si128(reinterpret_cast<const __m128i*>(low+1024+j*16)) : _mm_setzero_si128();
                __m256i bytes = _mm256_inserti128_si256(_mm256_castsi128_si256(lo), hi, 1);
                __m512i x = _mm512_cvtepu8_epi16(bytes);
                #pragma GCC unroll 16
                for (int r = 0; r < R; ++r)
                    acc[r] = _mm512_add_epi32(acc[r], _mm512_madd_epi16(x, _mm512_set1_epi32(qs[r][j])));
            }
            const int count = std::min(16, p.n-b);
            const __mmask16 valid = __mmask16((1u << count)-1u);
            const __m512i norms = _mm512_maskz_loadu_epi32(valid, p.norms.data()+b);
            for (int r = 0; r < std::min(R, nq-qa); ++r) {
                __m512i distance = _mm512_sub_epi32(_mm512_add_epi32(norms, _mm512_set1_epi32(qnorm[qa+r])), _mm512_slli_epi32(acc[r], 1));
                __m512 values = _mm512_cvtepi32_ps(distance);
                auto& heap = heaps[qa+r];
                float limit = heap.size() == size_t(k) ? heap.front().distance : INFINITY;
                unsigned mask = unsigned(_mm512_cmp_ps_mask(values, _mm512_set1_ps(limit), _CMP_LE_OQ)) & unsigned(valid);
                if (!mask) continue;
                float lanes[16];
                _mm512_storeu_ps(lanes, values);
                for (int lane = 0; lane < count; ++lane) if (mask & (1u << lane)) {
                    Hit hit{lanes[lane], b+lane};
                    if (heap.size() < size_t(k)) {
                        heap.push_back(hit); std::push_heap(heap.begin(), heap.end(), less_hit);
                    } else if (less_hit(hit, heap.front())) replace_heap_root(heap, hit);
                }
            }
        }
    for (int qi = 0; qi < nq; ++qi) {
        auto& heap = heaps[qi];
        std::sort_heap(heap.begin(), heap.end(), less_hit);
        for (int j = 0; j < k; ++j) {
            ds[size_t(qi)*k+j] = heap[j].distance;
            ids[size_t(qi)*k+j] = heap[j].id;
        }
    }
    return 0;
}

extern "C" int v3_avx512_search(void* ptr, const float* q, int nq, int k,
                                 int rows, int block, float* ds, int* ids) {
    if (!v3_avx512_supported()) return 5;
    if (!ptr || !q || !ds || !ids || nq < 1 || nq > 2147483631 || (rows != 8 && rows != 16) ||
        (block != 128 && block != 256)) return 2;
    auto& p = *static_cast<Packed*>(ptr);
    if (p.d != 128 || p.n > 2147483391 || p.bytes.empty() || p.aligned || !p.a.empty() || k < 1 || k > p.n) return 2;
    if (!byte_coordinates(q, size_t(nq)*128, 128)) return 3;
    try {
        return rows == 8 ? v3_dot512<8>(p, q, nq, k, block, ds, ids)
                         : v3_dot512<16>(p, q, nq, k, block, ds, ids);
    } catch (...) { return 6; }
}
