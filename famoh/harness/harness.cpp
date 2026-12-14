// STEP 2.3 harness: REAL 2015 CTString::PrintF/VPrintF bodies (real_printf_bodies.inc)
// compiled verbatim from Engine/Base/CTString.cpp; allocator shims only.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdarg>
typedef long INDEX;
#define FOREVER for(;;)
static void* AllocMemory(size_t n){ return malloc(n); }
static void GrowMemory(void** p, size_t n){ *p = realloc(*p, n); }
static void FreeMemory(void* p){ free(p); }
#define STRING_CHECKMEMORY()
#define _vsnprintf vsnprintf
template<class T> class TLVar { T v; public: TLVar(T x):v(x){} operator T(){return v;} };
class CTString {
public:
  char str_String[5120];
  CTString(){ str_String[0]=0; }
  CTString& operator=(const char* s){ strncpy(str_String, s, sizeof(str_String)-1); return *this; }
  INDEX PrintF(const char *strFormat, ...);
  INDEX VPrintF(const char *strFormat, va_list arg);
};
#include "real_printf_bodies.inc"
int main(){
  // Acceptance render: 3 channels, count=0 ("0 when down" — honest, no synthesized counts)
  for (int iServerNo = 1; iServerNo <= 3; iServerNo++) {
    CTString strServerName;
    strServerName.PrintF("\xca\xc7\xd2 %d (%d)", iServerNo, 0);   // exact call-site format
    printf("subNum=%d count=0 len=%zu hex=", iServerNo, strlen(strServerName.str_String));
    for (size_t i = 0; i < strlen(strServerName.str_String); i++) printf("%02x", (unsigned char)strServerName.str_String[i]);
    printf("\n");
  }
  // Binding proof: distinct per-channel values (format-test values, NOT game counts)
  int testv[3] = {7, 123, 4567};
  for (int iServerNo = 1; iServerNo <= 3; iServerNo++) {
    CTString strServerName;
    strServerName.PrintF("\xca\xc7\xd2 %d (%d)", iServerNo, testv[iServerNo-1]);
    printf("subNum=%d count<%d> len=%zu hex=", iServerNo, testv[iServerNo-1], strlen(strServerName.str_String));
    for (size_t i = 0; i < strlen(strServerName.str_String); i++) printf("%02x", (unsigned char)strServerName.str_String[i]);
    printf("\n");
  }
  return 0;
}
