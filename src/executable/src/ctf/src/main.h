#ifndef MAIN_H
#define MAIN_H

#include <windows.h>

void register_class(HINSTANCE hInstance);
void create_window(HINSTANCE hInstance);
void create_image(HWND hwnd);
LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam);

#endif
