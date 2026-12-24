// SPDX-License-Identifier: Apache-2.0
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "pqc.h"

static void test_sha3_and_hex(void) {
    uint8_t digest[32];
    char hex[65];
    vss_sha3_256((const uint8_t *)"", 0, digest);
    vss_hex_encode(digest, 32, hex);
    assert(strcmp(hex, "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a") == 0);

    uint8_t decoded[32];
    assert(vss_hex_decode(hex, decoded, 32));
    assert(vss_ct_memeq(digest, decoded, 32));
    /* Negative hex decode tests */
    assert(!vss_hex_decode(NULL, decoded, 32));
    assert(!vss_hex_decode("abc", decoded, 2));          /* odd length */
    assert(!vss_hex_decode("zzzz", decoded, 2));         /* invalid chars */
    assert(!vss_hex_decode("001122", decoded, 2));       /* too long */
    assert(!vss_hex_decode("00", decoded, 2));           /* too short */
    assert(vss_hex_decode("", decoded, 0));              /* valid empty */
    printf("PASS: FIPS 202 SHA3-256(\"\") vector & CT hex_decode validation\n");
}

static void test_secure_wipe(void) {
    uint8_t secret[64];
    assert(vss_csprng(secret, sizeof(secret)));
    vss_secure_wipe(secret, sizeof(secret));
    uint8_t zeros[64];
    memset(zeros, 0, sizeof(zeros));
    assert(vss_ct_memeq(secret, zeros, sizeof(secret)));
    printf("PASS: vss_secure_wipe zeroizes secret buffer\n");
}

static void test_hkdf_sha3_256(void) {
    const uint8_t ikm[32] = { 0x0b, 0x0b, 0x0b, 0x0b };
    const uint8_t salt[16] = { 0x00, 0x01, 0x02, 0x03 };
    uint8_t k_enc[32], k_mac[32], k_hs[32], k_enc2[32];
    assert(vss_hkdf_sha3_256(salt, sizeof(salt), ikm, sizeof(ikm), (const uint8_t *)"enc", 3, k_enc, 32));
    assert(vss_hkdf_sha3_256(salt, sizeof(salt), ikm, sizeof(ikm), (const uint8_t *)"mac", 3, k_mac, 32));
    assert(vss_hkdf_sha3_256(salt, sizeof(salt), ikm, sizeof(ikm), (const uint8_t *)"handshake", 9, k_hs, 32));
    assert(vss_hkdf_sha3_256(salt, sizeof(salt), ikm, sizeof(ikm), (const uint8_t *)"enc", 3, k_enc2, 32));
    /* Deterministic for identical inputs */
    assert(vss_ct_memeq(k_enc, k_enc2, 32));
    /* Domain separation: distinct info strings produce distinct keys */
    assert(!vss_ct_memeq(k_enc, k_mac, 32));
    assert(!vss_ct_memeq(k_enc, k_hs, 32));
    assert(!vss_ct_memeq(k_mac, k_hs, 32));
    /* Negative checks */
    assert(!vss_hkdf_sha3_256(salt, sizeof(salt), ikm, sizeof(ikm), (const uint8_t *)"x", 1, NULL, 32));
    assert(!vss_hkdf_sha3_256(salt, sizeof(salt), ikm, sizeof(ikm), (const uint8_t *)"x", 1, k_enc, 0));
    /* Multi-block expand (>32 bytes) */
    uint8_t okm64[64];
    assert(vss_hkdf_sha3_256(NULL, 0, ikm, sizeof(ikm), (const uint8_t *)"stream", 6, okm64, sizeof(okm64)));
    assert(!vss_ct_memeq(okm64, okm64 + 32, 32));
    printf("PASS: HKDF-SHA3-256 extract/expand & domain separation\n");
}

static void test_mlkem_all_levels(void) {
    /* 768 default */
    uint8_t pk[VSS_MLKEM1024_PK_BYTES], sk[VSS_MLKEM1024_SK_BYTES];
    uint8_t ct[VSS_MLKEM1024_CT_BYTES], ss1[32], ss2[32], ss_bad[32];
    int levels[3] = { 512, 768, 1024 };
    for (int i = 0; i < 3; i++) {
        int lv = levels[i];
        assert(vss_mlkem_keygen(lv, pk, sk));
        assert(vss_mlkem_encaps(lv, ct, ss1, pk));
        assert(vss_mlkem_decaps(lv, ss2, ct, sk));
        assert(vss_ct_memeq(ss1, ss2, 32));
        ct[0] ^= 0x01;
        assert(vss_mlkem_decaps(lv, ss_bad, ct, sk));
        assert(!vss_ct_memeq(ss1, ss_bad, 32));
    }
    assert(!vss_mlkem_keygen(999, pk, sk));
    printf("PASS: FIPS 203 ML-KEM-512/768/1024 encaps/decaps & implicit rejection\n");
}

static void test_hybrid_kem(void) {
    uint8_t pk[VSS_HYBRID_PK_BYTES], sk[VSS_HYBRID_SK_BYTES];
    uint8_t ct[VSS_HYBRID_CT_BYTES];
    uint8_t ss1[32], ss2[32], ss64_1[64], ss64_2[64];
    assert(vss_hybrid_kem_keygen(pk, sk));
    assert(vss_hybrid_kem_encaps(ct, ss1, pk));
    assert(vss_hybrid_kem_decaps(ss2, ct, sk));
    assert(vss_ct_memeq(ss1, ss2, 32));

    assert(vss_hybrid_kem64_encaps(ct, ss64_1, pk));
    assert(vss_hybrid_kem64_decaps(ss64_2, ct, sk));
    assert(vss_ct_memeq(ss64_1, ss64_2, 64));

    ct[0] ^= 0x40;
    uint8_t ss64_bad[64];
    assert(vss_hybrid_kem64_decaps(ss64_bad, ct, sk));
    assert(!vss_ct_memeq(ss64_1, ss64_bad, 64));
    printf("PASS: Hybrid X25519 + ML-KEM-768 KEM (32B & 64B SS)\n");
}

static void test_mldsa65_and_legacy_pqsig(void) {
    uint8_t pk[VSS_MLDSA65_PK_BYTES], sk[VSS_MLDSA65_SK_BYTES];
    uint8_t sig[VSS_MLDSA65_SIG_BYTES];
    size_t sig_len = 0;
    const char *msg = "QuantumShield FIPS 204 ML-DSA-65 release manifest";
    assert(vss_mldsa65_keygen(pk, sk));
    assert(vss_mldsa65_sign(sig, &sig_len, (const uint8_t *)msg, strlen(msg), sk));
    assert(sig_len == VSS_MLDSA65_SIG_BYTES);
    assert(vss_mldsa65_verify(sig, sig_len, (const uint8_t *)msg, strlen(msg), pk));
    assert(!vss_mldsa65_verify(sig, sig_len, (const uint8_t *)"Tampered", 8, pk));
    sig[10] ^= 0x80;
    assert(!vss_mldsa65_verify(sig, sig_len, (const uint8_t *)msg, strlen(msg), pk));
    printf("PASS: FIPS 204 ML-DSA-65 sign/verify & tamper rejection\n");

    uint8_t lpk[VSS_PQSIG_PK_BYTES], lsk[VSS_PQSIG_SK_BYTES], lsig[VSS_PQSIG_SIG_BYTES];
    assert(vss_pqsig_keygen(lpk, lsk));
    assert(vss_pqsig_sign(lsig, (const uint8_t *)msg, strlen(msg), lsk));
    assert(vss_pqsig_verify(lsig, (const uint8_t *)msg, strlen(msg), lpk));
    assert(!vss_pqsig_verify(lsig, (const uint8_t *)"Tampered", 8, lpk));
    lsig[100] ^= 0x80;
    assert(!vss_pqsig_verify(lsig, (const uint8_t *)msg, strlen(msg), lpk));
    printf("PASS: Legacy FORS+WOTS+ PQ-Sig sign/verify & tamper rejection\n");
}

static void test_pqaead_stream_and_nonce_cache(void) {
    uint8_t key[32], nonce[24], tag[32];
    assert(vss_csprng(key, 32) && vss_csprng(nonce, 24));
    const char *pt = "Secret payload protected against quantum adversaries";
    size_t pt_len = strlen(pt);
    uint8_t ct_buf[128], dec_buf[128];
    assert(vss_pqaead_encrypt(key, nonce, (const uint8_t *)pt, pt_len, (const uint8_t *)"aad", 3, ct_buf, tag));
    assert(vss_pqaead_decrypt(key, nonce, ct_buf, pt_len, (const uint8_t *)"aad", 3, tag, dec_buf));
    assert(memcmp(pt, dec_buf, pt_len) == 0);
    assert(!vss_pqaead_decrypt(key, nonce, ct_buf, pt_len, (const uint8_t *)"bad", 3, tag, dec_buf));
    ct_buf[0] ^= 0x01;
    assert(!vss_pqaead_decrypt(key, nonce, ct_buf, pt_len, (const uint8_t *)"aad", 3, tag, dec_buf));
    /* Empty plaintext roundtrip */
    assert(vss_pqaead_encrypt(key, nonce, NULL, 0, NULL, 0, NULL, tag));
    assert(vss_pqaead_decrypt(key, nonce, NULL, 0, NULL, 0, tag, NULL));

    /* QSHD v1 streaming chunked AEAD */
    VSS_QshdHeader hdr, hdr_out;
    memset(&hdr, 0, sizeof(hdr));
    hdr.version = VSS_QSHD_VERSION;
    hdr.alg_id = VSS_QSHD_ALG_PQAEAD;
    hdr.chunk_size = 1024;
    assert(vss_csprng(hdr.key_id, VSS_QSHD_KEY_ID_LEN));
    assert(vss_csprng(hdr.base_nonce, VSS_PQAEAD_NONCE_BYTES));

    size_t big_len = 5000;
    uint8_t *big_pt = (uint8_t *)malloc(big_len);
    uint8_t *stream_ct = (uint8_t *)malloc(big_len + 1024);
    uint8_t *stream_dec = (uint8_t *)malloc(big_len + 16);
    assert(big_pt && stream_ct && stream_dec);
    assert(vss_csprng(big_pt, big_len));

    size_t ct_len = 0, dec_len = 0;
    assert(vss_pqaead_stream_encrypt(key, &hdr, big_pt, big_len, stream_ct, big_len + 1024, &ct_len));
    assert(vss_pqaead_stream_decrypt(key, stream_ct, ct_len, &hdr_out, stream_dec, big_len + 16, &dec_len));
    assert(dec_len == big_len && memcmp(big_pt, stream_dec, big_len) == 0);
    assert(memcmp(hdr.key_id, hdr_out.key_id, VSS_QSHD_KEY_ID_LEN) == 0);

    /* Truncation / tamper rejection */
    assert(!vss_pqaead_stream_decrypt(key, stream_ct, ct_len - 1, &hdr_out, stream_dec, big_len + 16, &dec_len));
    stream_ct[VSS_QSHD_HEADER_LEN + 8] ^= 0xFF;
    assert(!vss_pqaead_stream_decrypt(key, stream_ct, ct_len, &hdr_out, stream_dec, big_len + 16, &dec_len));
    free(big_pt); free(stream_ct); free(stream_dec);

    /* Nonce reuse detector */
    VSS_NonceCache nc;
    vss_nonce_cache_init(&nc);
    assert(vss_nonce_cache_check_and_record(&nc, nonce));
    assert(!vss_nonce_cache_check_and_record(&nc, nonce));
    nonce[0] ^= 0x01;
    assert(vss_nonce_cache_check_and_record(&nc, nonce));
    printf("PASS: PQ-AEAD, QSHD v1 streaming chunked AEAD, & nonce reuse detection\n");
}

int main(void) {
    test_sha3_and_hex();
    test_secure_wipe();
    test_hkdf_sha3_256();
    test_mlkem_all_levels();
    test_hybrid_kem();
    test_mldsa65_and_legacy_pqsig();
    test_pqaead_stream_and_nonce_cache();
    printf("ALL C PQC TESTS PASSED!\n");
    return 0;
}
