// FamHawaii Thai patch for LastChaos Launcher (nicolasgomez1): proxy lua5.1.dll
// Real LuaJIT dll renamed to lua51j.dll. Only luaL_loadbuffer is intercepted;
// script text is patched (Thai captions, download-% only status) before loading.
#include <windows.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include "repl.h"

typedef int (*lb_t)(void *, const char *, size_t, const char *);
static lb_t real_lb = NULL;

static char *replace_all(const char *src, size_t n, size_t *outn) {
    char *cur = (char *)malloc(n + 1);
    memcpy(cur, src, n); cur[n] = 0;
    size_t cn = n;
    for (int r = 0; r < NREPL; r++) {
        const char *a = REPL[r].a; size_t al = REPL[r].al;
        const char *b = REPL[r].b; size_t bl = REPL[r].bl;
        size_t cnt = 0;
        for (size_t i = 0; i + al <= cn; i++)
            if (memcmp(cur + i, a, al) == 0) { cnt++; i += al - 1; }
        if (!cnt) continue;
        size_t nn = cn + cnt * bl - cnt * al;
        char *nb = (char *)malloc(nn + 1);
        size_t j = 0;
        for (size_t i = 0; i < cn;) {
            if (i + al <= cn && memcmp(cur + i, a, al) == 0) {
                memcpy(nb + j, b, bl); j += bl; i += al;
            } else nb[j++] = cur[i++];
        }
        nb[j] = 0; free(cur); cur = nb; cn = j;
    }
    *outn = cn;
    return cur;
}

__declspec(dllexport) int luaL_loadbuffer(void *L, const char *buff, size_t sz, const char *name) {
    if (!real_lb) {
        HMODULE h = LoadLibraryA("lua51j.dll");
        real_lb = (lb_t)GetProcAddress(h, "luaL_loadbuffer");
    }
    // binary (precompiled) chunks are passed through untouched
    if (sz > 0 && buff[0] == 0x1b) return real_lb(L, buff, sz, name);
    if (GetFileAttributesA("fh_dump.flag") != INVALID_FILE_ATTRIBUTES) {
        FILE *f = fopen("fh_dump.txt", "ab");
        if (f) { fprintf(f, "\n===== CHUNK %s (%u) =====\n", name ? name : "?", (unsigned)sz); fwrite(buff, 1, sz, f); fclose(f); }
    }
    size_t nn; char *nb = replace_all(buff, sz, &nn);
    int rc = real_lb(L, nb, nn, name);
    free(nb);
    return rc;
}


#ifdef TESTHOOK
// TEST ONLY: Wine hangs under Thai locale, so test runs in English locale and converts cp874 text here (= what Thai Windows does).
static int WINAPI myDrawTextA(HDC h, LPCSTR s, int n, LPRECT r, UINT f) {
    WCHAR w[2048]; int k = MultiByteToWideChar(874, 0, s, n, w, 2047); if (k <= 0) return DrawTextA(h, s, n, r, f);
    return DrawTextW(h, w, k, r, f); }
static int WINAPI myDrawTextExA(HDC h, LPSTR s, int n, LPRECT r, UINT f, LPDRAWTEXTPARAMS p) {
    WCHAR w[2048]; int k = MultiByteToWideChar(874, 0, s, n, w, 2047); if (k <= 0) return DrawTextExA(h, s, n, r, f, p);
    return DrawTextExW(h, w, k, r, f, p); }
static void patch_iat(void) {
    BYTE *base = (BYTE *)GetModuleHandleA(NULL);
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    IMAGE_IMPORT_DESCRIPTOR *d = (IMAGE_IMPORT_DESCRIPTOR *)(base + nt->OptionalHeader.DataDirectory[1].VirtualAddress);
    FARPROC a = GetProcAddress(GetModuleHandleA("user32.dll"), "DrawTextA");
    FARPROC b = GetProcAddress(GetModuleHandleA("user32.dll"), "DrawTextExA");
    for (; d->Name; d++) {
        IMAGE_THUNK_DATA *t = (IMAGE_THUNK_DATA *)(base + d->FirstThunk);
        for (; t->u1.Function; t++) {
            FARPROC *pf = (FARPROC *)&t->u1.Function; FARPROC nf = NULL;
            if (*pf == a) nf = (FARPROC)myDrawTextA; else if (*pf == b) nf = (FARPROC)myDrawTextExA;
            if (nf) { DWORD o; VirtualProtect(pf, 4, PAGE_READWRITE, &o); *pf = nf; VirtualProtect(pf, 4, o, &o); }
        }
    }
}
#endif
BOOL WINAPI DllMain(HINSTANCE h, DWORD r, LPVOID p) {
#ifdef TESTHOOK
    if (r == DLL_PROCESS_ATTACH) patch_iat();
#endif
    return TRUE;
}
