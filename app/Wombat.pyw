"""Transparent Windows desktop companion. Run with Start-Wombat.cmd."""
import json
import math
import queue
import re
import subprocess
import threading
import time
import tkinter as tk
from tkinter import simpledialog, messagebox
from pathlib import Path
from urllib.parse import urlsplit
import webbrowser

from animation import COUNTS, POSES, RUMP_POSES, FPS, IDLE_FPS
from layout import W,H,TW,TH,ART,BUBBLES,bubble_geometry,art_point,WAKE_MS
import desktop
import language
import updates
import sys
import sound
import voice

HERE = Path(__file__).resolve().parent
SITES={'dot':'chatgpt.com','scheduled':'chatgpt.com','calendar':'calendar.google.com','gmail':'mail.google.com'}

def load_links():
    links=json.loads((HERE/'links.json').read_text(encoding='utf-8-sig'))
    for key,host in SITES.items():
        text=links[key]
        url=urlsplit(text)
        if url.scheme!='https' or url.netloc.lower()!=host or re.search(r'\s',text):
            raise ValueError(f'Invalid official link: {key}')
    return links

def hit_head(x,y):
    return (((x-93)/76)**2 + ((y-125)/58)**2 <=1 or
            (58<x<116 and 40<y<92) or (35<x<154 and 55<y<94))

def hit_rump(x,y):
    return ((x-225)/51)**2+((y-126)/70)**2<=1

def hit_body(x,y):
    return hit_head(x,y) or hit_rump(x,y) or ((x-161)/98)**2+((y-127)/74)**2<=1

class Wombat:
    def __init__(self,root,links,now=time.monotonic):
        self.root,self.links,self.now=root,links,now
        self.locale=language.load()
        self.coo=sound.enabled()
        self.popup=None
        self.language_badge=None
        self.sleep_delay=language.load_delay()
        self.wake_timer=None
        self.needs_exit=False
        self.dot=voice.load()
        self.opened=self.hidden=self.moved=self.modal=False
        self.side='right'
        self.offset=150
        self.pointer=self.last_head=self.last_zone=None
        self.motion_path=0.
        self.last_active=self.started=now()
        self.pose='idle'
        self.pose_index=0
        self.rump_index=0
        self.drag=None
        self.results=queue.SimpleQueue()
        self.update_results=queue.SimpleQueue()
        self.prefs=updates.load()
        self.checking=False
        self.next_check=0
        self.update_shown=False
        self.auto_enabled=False
        self.voice_busy=False
        self.status=None
        self.status_until=self.next_poll=0
        self.frames={}
        self.reactions={}
        self.fast_timer=False
        self.last_frame=None
        root.withdraw()
        root.title(self.t('袋熊大王','Wombat King'))
        root.overrideredirect(True)
        root.attributes('-topmost',True)
        self.bg='#efe9df'
        root.configure(bg=self.bg)
        self.c=tk.Canvas(root,bg=self.bg,bd=0,highlightthickness=0,width=TW,height=TH)
        self.c.pack()
        for event,handler in (
            ('<ButtonPress-1>',self.press),('<ButtonRelease-1>',self.release),
            ('<B1-Motion>',self.drag_move),('<Motion>',self.hover),('<Leave>',self.leave),
            ('<Button-3>',self.context)
        ):
            self.c.bind(event,handler)
        root.bind('<Escape>',lambda _:self.toggle(False))
        for key,target in [('1','dot'),('2','scheduled'),('3','calendar'),('4','gmail')]:
            root.bind(key,lambda _,target=target:self.choose(target) if self.opened else None)
        root.protocol('WM_DELETE_WINDOW',self.exit)
        root.update_idletasks()
        desktop.set_passive(root,True)
        self.layer=None
        if desktop.IS_WINDOWS:
            from layer import Layer
            self.layer=Layer(root)
        self.scene()
        if desktop.fullscreen_in_front(root):
            self.hidden=True
        else:
            root.deiconify()
            desktop.set_passive(root,True)
        self.loop()

    def t(self,zh,en):
        return en if self.locale=='en' else zh

    def peek(self,name):
        # Preserve idle and UI assets, bound the decoded one-shot animation cache.
        cache=self.frames if name.startswith(('idle','rest','ui_')) else self.reactions
        if name not in cache:
            cache[name]=tk.PhotoImage(file=str(HERE/'sprites'/(name+'.png')))
            if cache is self.reactions and len(cache)>12:
                del cache[next(iter(cache))]
        return cache[name]

    def place(self):
        l,t,r,b=desktop.work_area(self.root)
        w,h=(W,H) if self.opened else (TW,TH)
        inset=5 if self.opened else 0
        x=l+inset if self.side=='left' else r-w-inset
        # Keep the head level with the resting tab. No button appears under it.
        top=max(t+5,min(b-H-5,b-self.offset-H))
        y=top if self.opened else top+26
        if self.moved and self.drag:
            x,y=self.free_xy
        self.xy=(x,y)
        self.root.geometry(f'{w}x{h}{x:+d}{y:+d}')
        if self.layer:
            self.layer.present(self,force=True)

    def scene(self):
        self.c.delete('all')
        self.last_frame=None
        self.notice=None
        self.c.configure(width=W if self.opened else TW,height=H if self.opened else TH)
        if self.layer:
            self.place()
            return
        if self.opened:
            self.sprite=self.c.create_image(*ART,image=self.peek('idle00'),anchor='nw')
            self.draw_bubbles()
            self.notice=None
        else:
            name='rest_left' if self.side=='left' else 'rest'
            self.sprite=self.c.create_image(0,0,image=self.peek(name),anchor='nw')
        self.place()

    def boot_label(self):
        try:
            if desktop.startup_enabled():
                return self.t('开机自启 · 已开','Start at login · On')
            return self.t('开机自启 · 已关','Start at login · Off')
        except OSError:
            return self.t('无法读取自启','Startup unknown')

    def draw_bubbles(self,hover=None):
        if self.layer:
            return
        self.c.delete('orb')
        for spec in BUBBLES:
            key=spec[0]
            name=f'ui_{key}_{self.locale}{int(hover==key)}'
            a,b,_,_=bubble_geometry(spec)
            self.c.create_image(a,b,image=self.peek(name),anchor='nw',tags=('orb',key))

    def target(self,x,y):
        if not self.opened:
            return None
        x,y=x+.5,y+.5
        for spec in BUBBLES:
            a,b,d,e=bubble_geometry(spec)
            radius=(e-b)/2
            near=max(a+radius,min(x,d-radius))
            if (x-near)**2+(y-b-radius)**2<radius**2:
                return spec[0]
        return None

    def cancel_wake(self):
        if self.wake_timer is not None:
            self.root.after_cancel(self.wake_timer)
            self.wake_timer=None

    def wake(self):
        self.wake_timer=None
        if self.opened or self.hidden or self.modal or self.needs_exit or self.voice_busy:
            return
        px,py=self.root.winfo_pointerxy()
        if (0<=px-self.xy[0]<TW and 0<=py-self.xy[1]<TH
                and not desktop.fullscreen_in_front(self.root)):
            self.toggle(True)

    def hover(self,event):
        self.last_active=self.now()
        if not self.opened:
            self.c.configure(cursor='hand2')
            if self.wake_timer is None and not self.needs_exit and not self.modal:
                self.wake_timer=self.root.after(WAKE_MS,self.wake)
            return
        target=self.target(event.x,event.y)
        if target!=self.pointer:
            self.pointer=target
            if self.opened:
                self.draw_bubbles(target)
        x,y=art_point(event.x,event.y)
        zone='scratch' if hit_rump(x,y) else ('head' if hit_head(x,y) else None)
        if zone!=self.last_zone:
            self.motion_path=0
            self.last_head=None
            self.last_zone=zone
        self.c.configure(cursor='hand2' if target or not self.opened or hit_body(x,y) else '')
        if self.opened and not target and zone and not self.drag:
            now=self.now()
            if self.last_head:
                px,py,start,last,count=self.last_head
                if now-last<=.22 and now-start<=.8:
                    self.motion_path+=min(18,math.hypot(x-px,y-py))
                    self.last_head=x,y,start,now,count+1
                    if self.motion_path>=45 and count>=4 and now-start>=.14:
                        self.pet(zone)
                        self.motion_path=0
                        self.last_head=None
                    return
            self.motion_path=0
            self.last_head=x,y,now,now,1
        else:
            self.last_head=None
            self.motion_path=0

    def leave(self,_event):
        self.cancel_wake()
        self.pointer=None
        self.last_active=self.now()
        self.last_head=None
        self.motion_path=0
        if self.opened:
            self.draw_bubbles()

    def pet(self,zone=None):
        current=self.now()
        if self.pose!='idle' and current-self.started<COUNTS[self.pose]/FPS:
            return False
        if zone=='scratch':
            self.pose=RUMP_POSES[self.rump_index%len(RUMP_POSES)]
            self.rump_index+=1
        else:
            self.pose=POSES[self.pose_index%len(POSES)]
            self.pose_index+=1
        self.started=self.last_active=current
        if not self.fast_timer:
            desktop.frame_timer(True)
            self.fast_timer=True
        self.root.after_cancel(self.timer)
        self.loop()
        return True

    def press(self,event):
        if not self.opened:
            self.cancel_wake()
            return
        desktop.set_passive(self.root,False)
        desktop.activate(self.root)
        self.c.focus_set()
        dest=self.target(event.x,event.y)
        self.last_head=None
        self.last_active=self.now()
        if not dest and not hit_body(*art_point(event.x,event.y)):
            self.drag=None
            return
        self.drag=(event.x_root,event.y_root,*self.xy,dest)
        self.moved=False

    def drag_move(self,event):
        if not self.drag or not self.opened or self.drag[4]:
            return
        sx,sy,x,y,_=self.drag
        dx,dy=event.x_root-sx,event.y_root-sy
        if not self.moved and abs(dx)+abs(dy)<8:
            return
        self.moved=True
        l,t,r,b=desktop.work_area(self.root)
        self.free_xy=(min(max(l,x+dx),max(l,r-W)),min(max(t,y+dy),max(t,b-H)))
        self.place()

    def release(self,event):
        if not self.drag:
            return
        dest=self.drag[4]
        self.drag=None
        if self.moved:
            l,t,r,b=desktop.work_area(self.root)
            self.side='left' if self.free_xy[0]+W/2<(l+r)/2 else 'right'
            self.offset=max(8,b-self.free_xy[1]-H)
            self.moved=False
            self.place()
        elif dest and dest==self.target(event.x,event.y):
            self.choose(dest)
        elif not dest and hit_body(*art_point(event.x,event.y)):
            if self.coo:
                sound.play()
            self.pet('scratch' if hit_rump(*art_point(event.x,event.y)) else None)

    def toggle(self,want):
        if self.opened==want:
            return
        self.cancel_wake()
        self.language_badge=None
        self.opened=want
        self.drag=self.pointer=self.last_head=self.status=None
        self.moved=False
        self.pose='idle'
        self.last_active=self.started=self.now()
        desktop.set_passive(self.root,True)
        self.scene()
        if not want:
            px,py=self.root.winfo_pointerxy()
            self.needs_exit=0<=px-self.xy[0]<TW and 0<=py-self.xy[1]<TH

    def say(self,zh,en):
        self.status=(zh,en)
        self.status_until=self.now()+4

    def show_notice(self,now):
        if self.voice_busy:
            label=self.t('正在打开你的 Dot…','Opening your Dot…')
        elif self.status and now<self.status_until:
            label=self.t(*self.status)
        else:
            label={
                'call':self.t('用 Edge 发起语音通话','Voice call in Edge')
                       if self.dot!=voice.HOME else self.t('点此绑定大王对话','Link your Dot'),
                'dot':self.t('打开 Dot 对话','Open Dot chat'),
                'settings':self.t('设置与语言','Settings & language'),
            }.get(self.pointer)
        if label==self.notice:
            return
        self.notice=label
        if self.layer:
            return
        self.c.delete('notice')
        if label:
            width=min(W-32,max(82,13*len(label) if self.locale=='zh' else 7*len(label)))
            x=W//2
            for cx in [x-width//2,x+width//2]:
                self.c.create_oval(cx-10,0,cx+10,20,outline='',fill='#392a30',tags='notice')
            self.c.create_rectangle(x-width//2,0,x+width//2,20,fill='#392a30',outline='',tags='notice')
            self.c.create_text(x,10,text=label,font=('Microsoft YaHei UI',-11,'bold'),fill='#fff4dc',tags='notice')

    def link_dialog(self):
        self.modal=True
        try:
            value=simpledialog.askstring('ChatGPT Dot',self.t(
                '粘贴你的 Dot 在浏览器中的完整对话网址。留空解除绑定。\n仅保存到当前 Windows 用户。请勿粘贴分享链接。',
                'Paste the private conversation URL for your Dot.\nStored for this user only. Clear to unlink.'),
                parent=self.root,initialvalue='' if self.dot==voice.HOME else self.dot)
            if value is not None:
                voice.bind(value)
                self.dot=voice.load()
                self.say('已更新对话入口','Dot link updated')
        except ValueError:
            messagebox.showerror('ChatGPT Dot',self.t('需要 https://chatgpt.com/dots/ 下的对话地址',
                                 'Expected https://chatgpt.com/dots/…'),parent=self.root)
        except OSError:
            self.say('保存失败','Could not save link')
        finally:
            self.modal=False
            self.last_active=self.now()

    def choose(self,key):
        if key=='language':
            self.locale='zh' if self.locale=='en' else 'en'
            self.last_active=self.now()
            self.say('已切换到中文','English selected')
            try:
                language.save(self.locale)
            except OSError:
                self.say('本次有效，未保存','Session only')
            self.status_until=self.now()+1.6
            self.root.title(self.t('袋熊大王','Wombat King'))
            if self.opened:
                self.show_notice(self.now())
                self.draw_bubbles(self.pointer)
            else:
                self.language_badge=self.t('中文','English')
            if self.layer:
                self.layer.present(self,force=True)
        elif key=='startup':
            try:
                desktop.set_startup(not desktop.startup_enabled(),Path(__file__))
                self.say(self.boot_label(),self.boot_label())
            except OSError:
                self.say('没能修改自启','Could not change startup')
        elif key=='settings':
            self.context()
        elif key in ('call','dot'):
            if self.voice_busy:
                return
            if key=='call' and self.dot==voice.HOME:
                self.link_dialog()
                return
            self.voice_busy=True
            url=self.dot
            def launch():
                try:
                    result=voice.open_dot(url,call=key=='call')
                except (OSError,ValueError,subprocess.SubprocessError,webbrowser.Error):
                    result='failed'
                self.results.put(result)
            threading.Thread(target=launch,daemon=True).start()
        else:
            try:
                ok=webbrowser.open_new_tab(self.links[key])
            except (OSError,webbrowser.Error):
                ok=False
            if ok:
                self.toggle(False)
            else:
                self.say('无法打开浏览器','Could not open browser')

    def exit(self):
        if self.fast_timer:
            desktop.frame_timer(False)
        self.root.after_idle(self.root.destroy)

    def set_delay(self,seconds):
        self.sleep_delay=seconds
        try:
            language.save_delay(seconds)
        except OSError:
            self.say('本次有效，未保存','Session only')

    def check_version(self,manual=False):
        if self.checking:
            return
        self.checking=True
        self.prefs['checked']=time.time()
        updates.save(self.prefs)
        def worker():
            self.update_results.put((manual,updates.fetch()))
        threading.Thread(target=worker,daemon=True).start()

    def toggle_updates(self):
        self.prefs['auto']=not self.prefs.get('auto',True)
        self.next_check=0
        if not updates.save(self.prefs):
            messagebox.showwarning('DesktopWombat',self.t('无法保存偏好','Could not save preference'))

    def update_tick(self,now):
        if self.auto_enabled and now>=self.next_check:
            self.next_check=now+60
            age=time.time()-self.prefs.get('checked',0)
            if self.prefs.get('auto',True) and not self.hidden and (age>=86400 or age<0):
                self.check_version()
        if self.hidden or self.modal:
            return
        if not self.update_results.empty():
            manual,value=self.update_results.get_nowait()
            self.checking=False
            if value:
                self.prefs['latest']=value
                updates.save(self.prefs)
            if manual:
                self.modal=True
                try:
                    if updates.newer(value):
                        self.update_shown=True
                        if messagebox.askyesno('DesktopWombat',self.t(f'发现新版 {value}，打开下载页？',f'Open download page for {value}?')):
                            webbrowser.open(updates.PAGE)
                    else:
                        msg=self.t('已是最新版','Up to date') if value else self.t('检查失败，请稍后重试','Check failed. Try again later.')
                        messagebox.showinfo('DesktopWombat '+updates.VERSION,msg)
                finally:
                    self.modal=False
        latest=self.prefs.get('latest')
        if self.opened and not self.update_shown and self.prefs.get('auto',True) and updates.newer(latest):
            self.say(f'新版 {latest} · 右键下载',f'Update {latest} · Right-click')
            self.update_shown=True

    def context(self,event=None):
        self.cancel_wake()
        # Windows can deliver a menu selection after tk_popup returns. Retain the
        # menu, its Tcl commands and its radio variable until the next opening.
        if self.popup is not None:
            self.popup.destroy()
        menu=self.popup=tk.Menu(self.root,tearoff=False,font=('Microsoft YaHei UI',10))
        menu.add_command(label=self.t('切换到 English','Switch to 中文'),command=lambda:self.choose('language'))
        def toggle_coo():
            self.coo=not self.coo
            if not self.coo:
                sound.stop()
            sound.save(self.coo)
        menu.add_command(label=self.t('点击叫声 · 开','Click sound · On') if self.coo else
                               self.t('点击叫声 · 关','Click sound · Off'),command=toggle_coo)
        menu.add_command(label=self.boot_label(),command=lambda:self.choose('startup'))
        delays=tk.Menu(menu,tearoff=False,font=('Microsoft YaHei UI',10))
        self.delay_choice=tk.IntVar(master=menu,value=self.sleep_delay)
        for seconds in language.DELAYS:
            delays.add_radiobutton(label=self.t(f'{seconds} 秒',f'{seconds} s'),
                value=seconds,variable=self.delay_choice,command=lambda s=seconds:self.set_delay(s))
        menu.add_cascade(label=self.t(f'移开后收起 · {self.sleep_delay} 秒',
                                      f'Hide after · {self.sleep_delay} s'),menu=delays)
        latest=self.prefs.get('latest')
        if updates.newer(latest):
            menu.add_command(label=self.t(f'下载新版 {latest}',f'Download {latest}'),command=lambda:webbrowser.open(updates.PAGE))
        if event is not None:
            menu.add_separator()
            label=self.t('正在检查更新…','Checking…') if self.checking else self.t('检查更新','Check for updates')
            menu.add_command(label=label+' · '+updates.VERSION,command=lambda:self.check_version(True))
            enabled=self.prefs.get('auto',True)
            menu.add_command(label=self.t('自动检查更新 · 开','Auto-check · On') if enabled else self.t('自动检查更新 · 关','Auto-check · Off'),command=self.toggle_updates)
            menu.add_command(label=self.t('更换 Dot 对话链接…','Change Dot URL…'),command=self.link_dialog)
            if self.opened:
                menu.add_command(label=self.t('立即收起','Hide now'),command=lambda:self.toggle(False))
            menu.add_command(label=self.t('退出桌宠','Quit Wombat King'),command=self.exit)
        self.modal=True
        try:
            menu.tk_popup(*self.root.winfo_pointerxy())
        finally:
            self.modal=False
            self.last_active=self.now()
            if self.root.winfo_exists():
                menu.grab_release()

    def loop(self):
        now=self.now()
        self.update_tick(now)
        if self.language_badge and now>=self.status_until:
            self.language_badge=None
            if self.layer and not self.hidden:
                self.layer.present(self)
        try:
            result=self.results.get_nowait()
        except queue.Empty:
            result=None
        if result:
            self.voice_busy=False
            if result in ('requested','opened','manual'):
                self.toggle(False)
            else:
                self.say('未打开，请重试','Could not open ChatGPT')
        if now>=self.next_poll and not self.modal:
            self.next_poll=now+.25
            full=desktop.fullscreen_in_front(self.root)
            if full and not self.hidden:
                self.cancel_wake()
                self.toggle(False)
                self.root.withdraw()
                self.hidden=True
            elif self.hidden and not full:
                self.place()
                self.root.deiconify()
                desktop.set_passive(self.root,True)
                if self.layer:
                    self.layer.present(self,force=True)
                self.hidden=False
        if self.opened:
            elapsed=now-self.started
            if self.pose!='idle' and elapsed>=COUNTS[self.pose]/FPS:
                self.pose='idle'
                elapsed=0
                self.started=now
            rate=IDLE_FPS if self.pose=='idle' else FPS
            f=int(elapsed*rate)%COUNTS[self.pose]
            name=f'{self.pose}{f:02d}'
            if name!=self.last_frame:
                if not self.layer:
                    self.c.itemconfigure(self.sprite,image=self.peek(name))
                self.last_frame=name
            self.show_notice(now)
            if self.layer:
                self.layer.present(self)
            if not (self.drag or self.voice_busy or self.modal) and self.pose=='idle' and now-self.last_active>=self.sleep_delay:
                px,py=self.root.winfo_pointerxy()
                x,y=px-self.xy[0],py-self.xy[1]
                if not self.target(x,y) and not hit_body(*art_point(x,y)):
                    self.toggle(False)
        elif self.needs_exit:
            px,py=self.root.winfo_pointerxy()
            self.needs_exit=0<=px-self.xy[0]<TW and 0<=py-self.xy[1]<TH
        if self.fast_timer and self.pose=='idle':
            desktop.frame_timer(False)
            self.fast_timer=False
        delay=120
        if self.opened:
            deadline=self.started+(int(elapsed*rate)+1)/rate
            delay=max(1,math.ceil(1000*(deadline-self.now())))
        self.timer=self.root.after(delay,self.loop)

if __name__=='__main__':
    root=tk.Tk()
    try:
        pet=Wombat(root,load_links())
        if '--smoke-test' in sys.argv:
            root.update_idletasks()
            if not pet.layer or not (HERE/'DotWindow.exe').is_file() or not (HERE/'sounds/coo.wav').is_file():
                raise SystemExit(2)
            pet.toggle(True)
            root.update_idletasks()
            pet.toggle(False)
            root.destroy()
            raise SystemExit(0)
        pet.auto_enabled=True
        pet.next_check=pet.now()+15
    except (OSError,ValueError,KeyError,tk.TclError) as err:
        if '--smoke-test' in sys.argv:
            raise SystemExit(1)
        root.withdraw()
        messagebox.showerror('Wombat King',str(err))
        root.destroy()
        raise SystemExit(1)
    root.mainloop()


