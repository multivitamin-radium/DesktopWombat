"""Launch a silent interaction preview and report actual Tk frame timings."""
import runpy
import tkinter as tk
import time
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parents[1] / 'app'
sys.path.insert(0, str(HERE))
from layout import ART,SCALE,WAKE_MS,W,H,TW,TH
from unittest.mock import patch
import tempfile
import language

app=runpy.run_path(str(HERE/'Wombat.pyw'))
root=tk.Tk()
pet=app['Wombat'](root,app['load_links']())
root.update()
print('rest:',root.winfo_viewable(),root.winfo_geometry())

def verify_alpha(w,h,solid):
    if not pet.layer:
        return
    import ctypes as c
    from ctypes import wintypes as win
    import desktop
    from layer import LAYERED
    surface=pet.layer
    pixels=c.string_at(surface.bits,W*H*4)
    levels={pixels[4*(y*W+x)+3] for y in range(h) for x in range(w)}
    print('alpha levels:',len(levels),'layered:',bool(desktop.get_style(surface.hwnd,-20)&LAYERED))
    assert len(levels)>100 and 0 in levels and 255 in levels
    assert desktop.get_style(surface.hwnd,-20)&LAYERED
    hit=desktop.api('WindowFromPoint',win.HWND,win.POINT)
    def ours(x,y):
        wnd=hit(win.POINT(pet.xy[0]+x,pet.xy[1]+y))
        return desktop.ancestor(wnd,2)==surface.hwnd
    print('solid hit:',ours(*solid),'clear corner hit:',ours(0,0))
    assert ours(*solid) and not ours(0,0)

verify_alpha(TW,TH,(36,50))
with patch.object(root,'winfo_pointerxy',return_value=(pet.xy[0]+12,pet.xy[1]+16)):
    pet.c.event_generate('<Motion>',x=12,y=16)
    root.after(WAKE_MS+100,root.quit)
    root.mainloop()
    assert pet.opened
root.update()
print('open:',root.winfo_viewable(),root.winfo_geometry())
verify_alpha(W,H,(100,70))
if pet.layer:
    pet.c.event_generate('<Motion>',x=117,y=144)
    pet.show_notice(pet.now())
    pet.layer.present(pet)
    assert pet.notice
    pet.c.event_generate('<Motion>',x=100,y=70)
def wait_for(seconds):
    root.after(round(seconds*1000),root.quit)
    root.mainloop()

def check_language():
    """Run the actual Tk callbacks after the popup returns, without changing user preferences."""
    import ctypes
    def call_pixels():
        # Only inspect the label inside our own rendered call button.
        buf=ctypes.string_at(pet.layer.bits,W*H*4)
        return b''.join(buf[(y*W+85)*4:(y*W+147)*4] for y in range(133,153))
    original=pet.locale
    other='en' if original=='zh' else 'zh'
    with tempfile.TemporaryDirectory() as folder, \
         patch.object(language,'preference_file',return_value=Path(folder)/'language.json'), \
         patch.object(tk.Menu,'tk_popup',return_value=None):
        if pet.layer:
            pet.pointer=None
            pet.layer.present(pet,force=True)
        before=call_pixels() if pet.layer else None
        for expected in (other,original):
            pet.context()
            root.after_idle(pet.popup.invoke,0)
            wait_for(.15)
            assert pet.locale==expected==language.load()
            assert root.title()==pet.t('袋熊大王','Wombat King')
            if pet.layer:
                assert (call_pixels()==before)==(expected==original)
            print('menu selection, preference and call label:',expected)
        pet.toggle(False)
        pet.context(True)
        pet.popup.invoke(0)
        assert pet.language_badge and not pet.opened and language.load()==other
        pet.context(True)
        pet.popup.invoke(0)
        assert language.load()==original
        pet.toggle(True)
        root.update()

def check_pose(name):
    times=[]
    prev=None
    for event in ('<ButtonPress-1>','<ButtonRelease-1>'):
        pet.c.event_generate(event,x=ART[0]+int(SCALE*220),y=ART[1]+int(SCALE*120))
    assert pet.pose==name
    start=time.monotonic()
    n=app['COUNTS'][name]
    def sample():
        nonlocal prev
        if pet.last_frame!=prev:
            prev=pet.last_frame
            if prev and prev.startswith(name):
                times.append(time.monotonic())
        if time.monotonic()-start < n/app['FPS']+.1:
            root.after(3,sample)
        else:
            root.quit()
    sample()
    root.mainloop()
    print(name,'frames observed:',len(times),'of',n)
    assert len(times)>0

def fullscreen_test():
    # Use a separate top-level window so the production detector sees a real
    # foreground HWND, not a mock. Never manipulate any external application.
    import desktop
    for opened in (False,True):
        pet.toggle(opened)
        root.update()
        test=tk.Toplevel(root)
        test.withdraw()
        test.title('Wombat fullscreen test')
        test.attributes('-alpha',.02)
        test.attributes('-fullscreen',True)
        test.deiconify()
        test.update()
        wait_for(.15)
        test.focus_force()
        desktop.activate(test)
        print('test focus:',desktop.fg_window()==desktop.handle(test),'covers screen:',desktop.fullscreen_in_front(root),'modal:',pet.modal)
        wait_for(.56)
        print('focus after:',desktop.fg_window()==desktop.handle(test),'covers screen:',desktop.fullscreen_in_front(root),'poll',round(pet.next_poll-time.monotonic(),2))
        print('fullscreen from', 'expanded' if opened else 'rest', 'hidden:',pet.hidden,
              'mapped:',root.winfo_ismapped())
        assert pet.hidden and not root.winfo_ismapped()
        test.attributes('-fullscreen',False)
        test.geometry('320x200+50+50')
        test.update()
        desktop.activate(test)
        wait_for(.85)
        print('restored:',not pet.hidden,'opened:',pet.opened,'mapped:',root.winfo_ismapped())
        test.destroy()
        assert not pet.hidden and not pet.opened and root.winfo_ismapped()

try:
    check_language()
    for name in app['RUMP_POSES']:
        check_pose(name)
    pet.toggle(False)
    root.update_idletasks()
    verify_alpha(TW,TH,(36,50))
    import sys
    if '--fullscreen' in sys.argv:
        fullscreen_test()
finally:
    root.destroy()

