import argparse, csv, sys, time
from qa import index, search, answer

def peak_mib(pid):
    if sys.platform != 'win32':
        import resource
        if pid:
            raise ValueError('Server PID measurement requires Windows')
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    import ctypes as c
    kernel = c.WinDLL('kernel32')
    kernel.OpenProcess.restype = c.c_void_p
    handle = c.c_void_p(kernel.OpenProcess(0x410,False,pid or __import__('os').getpid()))
    if not handle.value:
        raise c.WinError()
    # PROCESS_MEMORY_COUNTERS starts with two DWORDs then PeakWorkingSetSize.
    counters = (c.c_size_t * 10)()
    try:
        if not c.windll.psapi.GetProcessMemoryInfo(handle,c.byref(counters),c.sizeof(counters)):
            raise c.WinError()
        return counters[8//c.sizeof(c.c_size_t)]/1048576
    finally:
        kernel.CloseHandle(handle)

parser = argparse.ArgumentParser()
parser.add_argument('k',type=int,choices=[1,3])
parser.add_argument('--server-pid',type=int)
args = parser.parse_args()
db = index()
model = args.server_pid
mode = 'generation' if model else 'search'
with open('data/questions.csv',encoding='utf8') as source, open(f'{mode}{args.k}.csv','w',encoding='utf8',newline='') as out:
    writer = csv.writer(out)
    writer.writerow('id level question reference pages retrieved hit ms peak_MiB server_peak_MiB answer evidence correct hallucination notes'.split())
    for q in csv.DictReader(source):
        start = time.perf_counter()
        hits = search(db,q['question'],args.k)
        response = answer(q['question'],hits) if model else ''
        ms = (time.perf_counter()-start)*1000
        peak = peak_mib(None)
        pages = [str(p) for p,s in hits]
        hit = int(bool(set(pages).intersection(q['pages'].split('|')))) if q['pages'] else ''
        writer.writerow([*q.values(),'|'.join(pages),hit,round(ms,3),round(peak,2),round(peak_mib(model),2) if model else '',response,
                         '\n'.join(f'[p.{p}] {s}' for p,s in hits),'','',''])
