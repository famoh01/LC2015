// Print formatted to a string
INDEX CTString::PrintF(const char *strFormat, ...)
{
	va_list arg;
	va_start(arg, strFormat);
	return VPrintF(strFormat, arg);
}


//static _declspec(thread) INDEX _ctBufferSize = 0;
//static _declspec(thread) char *_pchBuffer = NULL;
static TLVar<INDEX> _ctBufferSize = 0;
//static TLVar<char*> _pchBuffer = NULL;

INDEX CTString::VPrintF(const char *strFormat, va_list arg)
{
	INDEX ctBufferSize = 0;
	char *pchBuffer = NULL;
	// if buffer was not allocated yet
	if (ctBufferSize==0) {
		// allocate it
   		//_ctBufferSize = 256;
    		// 256 very small buffer for /status/ server request - change to 5120 ... and repaet not worked! for this
		ctBufferSize = 5120;
		pchBuffer = (char*)AllocMemory(ctBufferSize);
	}

	// repeat
	INDEX iLen;
	FOREVER {
		// print to the buffer
		iLen = _vsnprintf(pchBuffer, ctBufferSize, strFormat, arg);
		// if printed ok
		if (iLen!=-1) {
			// stop
			break;
		}
		// increase the buffer size
		ctBufferSize += 256;
		GrowMemory((void**)&pchBuffer, ctBufferSize);
	}

	(*this) = pchBuffer;
	FreeMemory(pchBuffer);
	STRING_CHECKMEMORY();
	return iLen;
}

