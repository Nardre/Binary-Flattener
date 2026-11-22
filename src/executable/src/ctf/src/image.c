#include "image.h"
#include "image_data.h"
#include <stdlib.h>
#include <string.h>
#include "rc4.h"

HBITMAP hBitmap = NULL;
int imgW = 0;
int imgH = 0;

void censor(int width, int bpp, unsigned char *pixels) {
    int stride = ((width * bpp + 31) / 32) * 4;
        int bytes  = bpp / 8;
    int y0 = 620;
    int y1 = 820;
    int x0 = 330;
    int x1 = 530;

    for (int i = y0; i < y1; i++) {
        for (int j = x0; j < x1; j++) {
            unsigned char *p = pixels + i*stride + j*bytes;
            p[0] = p[1] = p[2] = 0;
        }
    }
    return;
}

HBITMAP LoadBitmapFromMemory(HDC hdc) {
    // dechiffre
    const unsigned char key[] = "Prologin2027";
    size_t keylen = sizeof(key) - 1;
    static unsigned char img_data[sizeof(img_data_crypt)];
    rc4_crypt(key, keylen, img_data_crypt, img_data, img_data_crypt_len);

    const BITMAPFILEHEADER *fh = (const BITMAPFILEHEADER *)img_data;
    if (fh->bfType != 0x4D42) // 'BM'
        return NULL;

    const BITMAPINFO *bi = (const BITMAPINFO *)(img_data + sizeof(BITMAPFILEHEADER));
    const BITMAPINFOHEADER *h = &bi->bmiHeader;
    int width  = h->biWidth;
    // int height = h->biHeight;
    int bpp = bi->bmiHeader.biBitCount;
    unsigned char *pixels = img_data + fh->bfOffBits;

    censor(width, bpp, pixels);

    return CreateDIBitmap(hdc, &bi->bmiHeader, CBM_INIT,
                          pixels, bi, DIB_RGB_COLORS);
}

BOOL load_image(void) {
    HDC hdc = GetDC(NULL);
    HBITMAP hOriginal = LoadBitmapFromMemory(hdc);
    ReleaseDC(NULL, hdc);

    if (hOriginal == NULL) {
        MessageBoxW(NULL, L"Impossible de charger l'image embarquée",
                    L"Erreur image", MB_ICONWARNING | MB_OK);
        return FALSE;
    }

    BITMAP bm;
    GetObjectW(hOriginal, sizeof(BITMAP), &bm);

    double SCALE = 0.5;
    imgW = (int)(bm.bmWidth  * SCALE);
    imgH = (int)(bm.bmHeight * SCALE);

    hBitmap = (HBITMAP)CopyImage(hOriginal, IMAGE_BITMAP, imgW, imgH, LR_COPYDELETEORG);
    return hBitmap != NULL;
}
