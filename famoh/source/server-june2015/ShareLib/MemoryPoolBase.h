#ifndef __MEMORYPOOLBASE_H__
#define __MEMORYPOOLBASE_H__

#include <assert.h>
#include <boost/pool/pool.hpp>
#include <boost/thread/recursive_mutex.hpp>

template <class T>
class MemoryPoolBase
{
public:
	MemoryPoolBase(void) {}
	virtual ~MemoryPoolBase(void) {}

	void * operator new (size_t size)
	{
		(void)size;
		return (void *)(pool_ref().malloc());
	}

	void * operator new (size_t size, void *p)
	{
		return p;
	}

	void operator delete (void *ptr)
	{
		pool_ref().free( (T *)ptr );
	}

	void operator delete (void *ptr, T *p)
	{
	}

private:
	// init-on-first-use: static-member pool used to be constructed by a dynamic
	// initializer whose order vs other TUs is undefined (gcc11 crashed in bnf's
	// global ctor before the pool existed). Function-local static removes that.
	static boost::pool<>& pool_ref()
	{
		static boost::pool<> s_pool(sizeof(T), 32);
		return s_pool;
	}
};

//////////////////////////////////////////////////////////////////////////

template <class T>
class MemoryPoolBaseWithMutex
{
public:
	MemoryPoolBaseWithMutex(void) {}
	virtual ~MemoryPoolBaseWithMutex(void) {}

	void * operator new (size_t size)
	{
		(void)size;

		boost::recursive_mutex::scoped_lock lock(mutex_ref());
		return (void *)(pool_ref().malloc());
	}

	void * operator new (size_t size, void *p)
	{
		return p;
	}

	void operator delete (void *ptr)
	{
		boost::recursive_mutex::scoped_lock lock(mutex_ref());
		pool_ref().free( (T *)ptr );
	}

	void operator delete (void *ptr, T *p)
	{
	}

private:
	static boost::pool<>& pool_ref()
	{
		static boost::pool<> s_pool(sizeof(T), 32);
		return s_pool;
	}

	static boost::recursive_mutex& mutex_ref()
	{
		static boost::recursive_mutex s_mutex;
		return s_mutex;
	}
};

#endif
