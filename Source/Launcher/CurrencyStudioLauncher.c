/* Transparent Windows launcher: no extraction, downloads or file mutation.
   It forwards arguments and exit status to the adjacent standalone application. */
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <wchar.h>
#include <stdlib.h>

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, PWSTR command, int show) {
    (void)instance; (void)previous; (void)command; (void)show;
    wchar_t root[32768], child[32768];
    DWORD length = GetModuleFileNameW(NULL, root, 32768);
    if (!length || length >= 32768) return 2;
    wchar_t *slash = wcsrchr(root, L'\\');
    if (!slash) return 2;
    *slash = 0;
    if (swprintf_s(child, 32768, L"%s\\CashStudioData\\App\\CurrencyStudioApp.exe", root) < 0) return 2;
    const wchar_t *tail = GetCommandLineW();
    if (*tail == L'"') { ++tail; while (*tail && *tail != L'"') ++tail; if (*tail) ++tail; }
    else { while (*tail && *tail != L' ' && *tail != L'\t') ++tail; }
    size_t capacity = wcslen(child) + wcslen(tail) + 4;
    wchar_t *arguments = (wchar_t *)calloc(capacity, sizeof(wchar_t));
    if (!arguments) return 3;
    swprintf_s(arguments, capacity, L"\"%s\"%s", child, tail);
    STARTUPINFOW startup = {0}; PROCESS_INFORMATION process = {0};
    startup.cb = sizeof(startup);
    /* Inherit the caller's directory/environment so relative CLI paths keep their meaning. */
    BOOL started = CreateProcessW(child, arguments, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &process);
    free(arguments);
    if (!started) {
        MessageBoxW(NULL, L"Could not start Currency Studio. Extract the entire folder, including CashStudioData\\App.", L"Currency Studio", MB_OK | MB_ICONERROR);
        return 4;
    }
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess, INFINITE);
    DWORD exitCode = 1;
    GetExitCodeProcess(process.hProcess, &exitCode);
    CloseHandle(process.hProcess);
    return (int)exitCode;
}
