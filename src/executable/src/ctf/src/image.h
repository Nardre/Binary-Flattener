#ifndef IMAGE_H
#define IMAGE_H

#include <windows.h>

extern HBITMAP hBitmap;
extern int imgW;
extern int imgH;

HBITMAP LoadBitmapFromMemory(HDC hdc);
HBITMAP LoadBitmapFromMemory_debug(HDC hdc);
BOOL    load_image(void);
void censor(int width, int bpp, unsigned char *pixels);

#endif
