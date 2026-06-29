import time
import os
import platform
import psutil

BOT_START_TIME = time.time()

def get_system_status() -> dict:
    uptime_seconds = int(time.time() - BOT_START_TIME)
    
    # Human-readable format
    days, remainder = divmod(uptime_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    if days > 0:
        uptime_str = f"{days}d {hours}h {minutes}m {seconds}s"
    else:
        uptime_str = f"{hours}h {minutes}m {seconds}s"
        
    # Get system CPU load
    cpu_percent = psutil.cpu_percent(interval=None)
    
    # Get physical RAM stats
    virtual_mem = psutil.virtual_memory()
    ram_used_mb = int(virtual_mem.used / (1024 * 1024))
    ram_total_mb = int(virtual_mem.total / (1024 * 1024))
    ram_percent = virtual_mem.percent
    
    # Get memory usage of this process
    process = psutil.Process(os.getpid())
    process_mem_mb = int(process.memory_info().rss / (1024 * 1024))
    
    return {
        "os": f"{platform.system()} {platform.release()}",
        "uptime": uptime_str,
        "cpu_percent": cpu_percent,
        "ram_used_mb": ram_used_mb,
        "ram_total_mb": ram_total_mb,
        "ram_percent": ram_percent,
        "process_mem_mb": process_mem_mb,
        "python_version": platform.python_version()
    }
