#include <windows.h>
#include "main.h"
#include "image.h"

int WINAPI wWinMain(HINSTANCE hInstance, HINSTANCE hPrev, PWSTR cmd, int show) {
    (void)hPrev; (void)cmd; (void)show;

    if (!load_image())
        return 1;

    register_class(hInstance);
    create_window(hInstance);

    MSG msg;
    while (GetMessageW(&msg, NULL, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    return (int)msg.wParam;
}

void register_class(HINSTANCE hInstance) {
    WNDCLASSW wc = {0};
    wc.lpszClassName = L"main";
    wc.hInstance     = hInstance;
    wc.lpfnWndProc   = WndProc;
    wc.hCursor       = LoadCursorW(NULL, IDC_ARROW);
    RegisterClassW(&wc);
}

void create_window(HINSTANCE hInstance) {
    RECT r = {0, 0, imgW, imgH};
    AdjustWindowRect(&r, WS_OVERLAPPEDWINDOW, FALSE);
    int w = r.right - r.left;
    int h = r.bottom - r.top;

    int posX = (GetSystemMetrics(SM_CXSCREEN) - w) / 2;
    int posY = (GetSystemMetrics(SM_CYSCREEN) - h) / 2;

    CreateWindowW(L"main", L"藁人形", WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                  posX, posY, w, h,
                  NULL, NULL, hInstance, NULL);
}

void create_image(HWND hwnd)
{
    HWND hsti = CreateWindowW(L"Static", L"", WS_CHILD | WS_VISIBLE | SS_BITMAP,
                              0, 0, imgW, imgH,
                              hwnd, NULL, NULL, NULL);
    SendMessageW(hsti, STM_SETIMAGE, IMAGE_BITMAP, (LPARAM)hBitmap);
}

LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
    switch (msg) {
        case WM_CREATE:
            create_image(hwnd);
            return 0;

        case WM_KEYDOWN:
            if (wParam == VK_ESCAPE)
                DestroyWindow(hwnd);
            return 0;

        case WM_DESTROY:
            DeleteObject(hBitmap);
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProcW(hwnd, msg, wParam, lParam);
}
