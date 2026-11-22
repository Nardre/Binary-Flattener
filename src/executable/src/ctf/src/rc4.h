#ifndef RC4_H
#define RC4_H

#include <stddef.h>
void rc4_crypt(const unsigned char *key, size_t keylen,
               const unsigned char *in, unsigned char *out, size_t len);
#endif

