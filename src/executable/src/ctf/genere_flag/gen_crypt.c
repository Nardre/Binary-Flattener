#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include "image_data.h"

static void rc4_crypt(const unsigned char *key, size_t keylen,
                      const unsigned char *in, unsigned char *out, size_t len) {
    unsigned char S[256];
    int i, j;

    for (i = 0; i < 256; i++) S[i] = (unsigned char)i;

    j = 0;
    for (i = 0; i < 256; i++) {
        j = (j + S[i] + key[i % keylen]) & 0xFF;
        unsigned char t = S[i]; S[i] = S[j]; S[j] = t;
    }

    i = 0; j = 0;
    for (size_t n = 0; n < len; n++) {
        i = (i + 1) & 0xFF;
        j = (j + S[i]) & 0xFF;
        unsigned char t = S[i]; S[i] = S[j]; S[j] = t;
        out[n] = in[n] ^ S[(S[i] + S[j]) & 0xFF];
    }
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        fprintf(stderr, "usage: %s <key>\n", argv[0]);
        return 1;
    }
    const unsigned char *key = (const unsigned char *)argv[1];
    size_t keylen = strlen(argv[1]);

    unsigned char *out = malloc(img_len);
    if (!out)
        return 1;

    rc4_crypt(key, keylen, img_data, out, img_len);

    printf("static const unsigned char img_data_crypt[] = {");
    for (unsigned int n = 0; n < img_len; n++) {
        if (n % 12 == 0) printf("\n    ");
        printf("0x%02x,", out[n]);
    }
    printf("\n};\n");
    printf("static const unsigned int img_data_crypt_len = %u;\n", img_len);

    free(out);
    return 0;
}
