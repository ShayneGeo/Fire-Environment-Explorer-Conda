"""Native Windows entry point: launch and stop the loopback browser application."""
import json
import logging
from logging.handlers import RotatingFileHandler
import sys
import threading
import webbrowser
from urllib.request import build_opener, ProxyHandler
import server

URL = f'http://127.0.0.1:{server.PORT}/'

def smoke_test():
    assert server.STATIONS.is_file()
    assert server.station_ids('20503') == ['20503']
    for name in ('index.html','plotly.min.js','release.js','fee6.js'):
        assert (server.WEB_ROOT / name).is_file(), name
    return 0

def main():
    if '--smoke-test' in sys.argv:
        return smoke_test()
    import tkinter as tk
    from tkinter import messagebox, ttk
    root = tk.Tk()
    root.withdraw()
    try:
        server.ensure_workspace()
        logfile = server.USER_ROOT / 'launcher.log'
        logging.basicConfig(level=logging.INFO, handlers=[RotatingFileHandler(logfile,maxBytes=1_000_000,backupCount=2,encoding='utf-8')], format='%(asctime)s %(levelname)s %(message)s')
        # A GUI-mode frozen executable has no stdout/stderr.
        if sys.stdout is None or sys.stderr is None:
            stream = open(logfile,'a',encoding='utf-8',buffering=1)
            if sys.stdout is None: sys.stdout = stream
            if sys.stderr is None: sys.stderr = stream
        smoke_test()
        try:
            httpd = server.LocalServer(('127.0.0.1',server.PORT),server.Handler)
        except OSError:
            try:
                opener = build_opener(ProxyHandler({}))
                with opener.open(URL+'api/health',timeout=2) as response:
                    health = json.load(response)
                if health.get('app')=='Fire Environment Explorer' and health.get('version')==server.APP_VERSION:
                    webbrowser.open(URL,new=2)
                    root.destroy()
                    return 0
            except Exception:
                pass
            raise RuntimeError('Port 8766 is occupied. Close any earlier FEE launcher or server before opening this version.')
        thread=threading.Thread(target=httpd.serve_forever,kwargs={'poll_interval':0.25},daemon=True)
        thread.start()
    except Exception as exc:
        messagebox.showerror('Fire Environment Explorer',str(exc),parent=root)
        root.destroy()
        return 1
    root.title('Fire Environment Explorer '+server.APP_VERSION)
    try: root.iconbitmap(str(server.APP_ROOT/'fee.ico'))
    except tk.TclError: pass
    root.resizable(False,False)
    frame=ttk.Frame(root,padding=22);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='Fire Environment Explorer',font=('Segoe UI',16,'bold')).pack(anchor='w')
    ttk.Label(frame,text=f'Version {server.APP_VERSION} | Local server running').pack(anchor='w',pady=(4,10))
    ttk.Label(frame,text='Keep this window open while using FEE.\nClose it to stop the local server.').pack(anchor='w')
    buttons=ttk.Frame(frame);buttons.pack(fill='x',pady=(18,0))
    def open_browser():
        if not webbrowser.open(URL,new=2):
            messagebox.showinfo('Open FEE',URL,parent=root)
    def stop():
        httpd.shutdown();httpd.server_close();root.destroy()
    ttk.Button(buttons,text='Open FEE',command=open_browser).pack(side='left',padx=(0,8))
    ttk.Button(buttons,text='Stop and exit',command=stop).pack(side='left')
    root.protocol('WM_DELETE_WINDOW',stop)
    root.deiconify();root.after(150,open_browser);root.mainloop()
    return 0

if __name__=='__main__':
    raise SystemExit(main())
