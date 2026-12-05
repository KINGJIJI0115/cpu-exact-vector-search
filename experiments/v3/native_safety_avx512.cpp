#include "build/avx512/candidate.cpp"
#include <cassert>
#include <limits>

int main() {
    if (!v3_avx512_supported()) {
        assert(v3_avx512_search(nullptr, nullptr, 1, 1, 8, 128, nullptr, nullptr) == 5);
        std::cout << "{\"status\":\"passed\",\"unsupported_guard\":true}\n";
        return 0;
    }
    int cases = 0;
    for (int n : {1, 7, 8, 9, 15, 16, 17, 31, 129}) {
        std::vector<unsigned char> x(size_t(n)*128);
        for (size_t j = 0; j < x.size(); ++j) x[j] = (j*37+19)%256;
        for (int j = 0; j < 128; ++j) x[j] = 0;
        if (n > 1) for (int j = 0; j < 128; ++j) x[128+j] = 255;
        if (n > 2) for (int j = 0; j < 128; ++j) x[256+j] = 0;
        void* handle = compact_create_u8(x.data(), n, 128);
        assert(handle && compact_float_payload(handle) == 0);
        float unused = 0; int unused_id = 0;
        assert(v3_avx512_search(handle, &unused, 2147483632, 1, 8, 128, &unused, &unused_id) == 2);
        auto* packed = static_cast<Packed*>(handle);
        packed->n = 2147483392;
        assert(v3_avx512_search(handle, &unused, 1, 1, 8, 128, &unused, &unused_id) == 2);
        packed->n = n;
        for (int nq : {1, 7, 8, 9, 16, 17}) for (int k : {1, n}) {
            std::vector<float> q(size_t(nq)*128), ds(size_t(nq)*k);
            std::vector<int> ids(size_t(nq)*k);
            for (size_t j = 0; j < q.size(); ++j) q[j] = (j*13+11)%256;
            for (int j = 0; j < 128; ++j) q[j] = 255;
            if (nq > 1) for (int j = 0; j < 128; ++j) q[128+j] = 0;
            std::vector<std::vector<std::pair<int,int>>> answer(nq);
            for (int qi = 0; qi < nq; ++qi) {
                for (int b = 0; b < n; ++b) {
                    int total = 0;
                    for (int j = 0; j < 128; ++j) { int diff = int(q[size_t(qi)*128+j])-int(x[size_t(b)*128+j]); total += diff*diff; }
                    answer[qi].push_back({total, b});
                }
                std::sort(answer[qi].begin(), answer[qi].end());
            }
            for (int rows : {8,16}) for (int block : {128,256}) {
                assert(v3_avx512_search(handle,q.data(),nq,k,rows,block,ds.data(),ids.data()) == 0);
                for (int qi = 0; qi < nq; ++qi) for (int j = 0; j < k; ++j) {
                    assert(ds[size_t(qi)*k+j] == answer[qi][j].first);
                    assert(ids[size_t(qi)*k+j] == answer[qi][j].second);
                }
                ++cases;
            }
            assert(v3_avx512_search(handle,q.data(),nq,k,8,8,ds.data(),ids.data()) == 2);
            assert(v3_avx512_search(handle,q.data(),nq,k,4,128,ds.data(),ids.data()) == 2);
            for (float invalid : {-1.f, 256.f, .5f, std::numeric_limits<float>::quiet_NaN()}) {
                q[0] = invalid;
                assert(v3_avx512_search(handle,q.data(),nq,k,8,128,ds.data(),ids.data()) == 3);
            }
        }
        packed_destroy(handle);
    }
    std::cout << "{\"status\":\"passed\",\"native_cases\":" << cases << ",\"asan_ubsan\":true}\n";
}
