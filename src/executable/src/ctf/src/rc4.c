#include "rc4.h"
#include <stddef.h>
#include "image_data.h"
#include <stdio.h>

void rc4_crypt(const unsigned char *key, size_t keylen,
               const unsigned char *in, unsigned char *out, size_t len) {
    // init
    unsigned char S[256];
    int i, j;

    // S[] = 0, 1, ..., 255
    for (i = 0; i < 256; i++)
        S[i] = i;

    // shuffle S with key
    j = 0;
    for (i = 0; i < 256; i++) {
        j = (j + S[i] + key[i % keylen]) & 0xFF;
        unsigned char tmp = S[i];
        S[i] = S[j];
        S[j] = tmp;
    }

    // crypt
    i = 0;
    j = 0;

    for (size_t n = 0; n < len; n++) {
        i = (i + 1) & 0xFF;
        j = (j + S[i]) & 0xFF;

        unsigned char tmp = S[i];
        S[i] = S[j];
        S[j] = tmp;

        unsigned char k = S[(S[i] + S[j]) & 0xFF];
        out[n] = in[n] ^ k;
    }
}
