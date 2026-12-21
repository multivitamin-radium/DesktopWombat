"""Per-pixel Windows alpha compositing for the Tk window using system GDI+."""
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path

import desktop
from layout import ART,BUBBLES,W,H,TW,TH,SPRITE,bubble_geometry

P=c.c_void_p
gdip=c.WinDLL("gdiplus")
gdi=c.WinDLL("gdi32",use_last_error=True)
for name in ('CreateCompatibleDC','CreateDIBSection','SelectObject'):
    getattr(gdi,name).restype=P
update=desktop.api('UpdateLayeredWindow',w.BOOL,w.HWND,w.HDC,P,P,w.HDC,P,w.DWORD,P,w.DWORD)
LAYERED=0x80000
PARGB=0xE200B
ASSETS=Path(__file__).resolve().parent/'sprites'

class Startup(c.Structure):
    _fields_=[('version',w.UINT),('callback',P),('thread',w.BOOL),('codecs',w.BOOL)]

class Bounds(c.Structure):
    _fields_=[(name,c.c_float) for name in ('x','y','width','height')]

def check(status):
    if status:
        raise OSError('GDI+ status %d' % status)

def create(function,*args):
    ptr=P()
    check(function(*args,c.byref(ptr)))
    return ptr

class Layer:
    def __init__(self,root):
        self.hwnd=desktop.handle(root)
        style=desktop.get_style(self.hwnd,-20)
        desktop.set_style(self.hwnd,-20,style|LAYERED)
        self.token=P()
        check(gdip.GdiplusStartup(c.byref(self.token),c.byref(Startup(1)),None))
        self.dc=P(gdi.CreateCompatibleDC(None))
        self.bits=P()
        # A top-down 32-bit DIB. GDI+ writes premultiplied BGRA directly into it.
        header=(c.c_int32*10)(40,W,-H,1|(32<<16))
        self.dib=P(gdi.CreateDIBSection(self.dc,c.byref(header),0,c.byref(self.bits),None,0))
        if not self.dib:
            raise c.WinError(c.get_last_error())
        self.old=P(gdi.SelectObject(self.dc,self.dib))
        self.buffer=create(gdip.GdipCreateBitmapFromScan0,W,H,W*4,PARGB,self.bits)
        self.g=create(gdip.GdipGetImageGraphicsContext,self.buffer)
        check(gdip.GdipSetSmoothingMode(self.g,4))
        check(gdip.GdipSetTextRenderingHint(self.g,4))
        self.ink=create(gdip.GdipCreateSolidFill,0xff392a30)
        self.cream=create(gdip.GdipCreateSolidFill,0xfffff4dc)
        self.family=create(gdip.GdipCreateFontFamilyFromName,'Microsoft YaHei UI',None)
        self.font=create(gdip.GdipCreateFont,self.family,c.c_float(11),1,2)
        self.fmt=create(gdip.GdipCreateStringFormat,0,0)
        check(gdip.GdipSetStringFormatAlign(self.fmt,1))
        check(gdip.GdipSetStringFormatLineAlign(self.fmt,1))
        self.images={}
        self.previous=None
        self.presentations=0
        root.bind('<Destroy>',lambda ev:self.close() if ev.widget is root else None,add='+')

    def draw(self,name,x,y,width,height):
        if name not in self.images:
            # Decode into an independent bitmap to release the PNG file immediately.
            source=create(gdip.GdipLoadImageFromFile,str(ASSETS/(name+'.png')))
            try:
                image=create(gdip.GdipCloneBitmapAreaI,0,0,width,height,PARGB,source)
            finally:
                gdip.GdipDisposeImage(source)
            self.images[name]=image
            if len(self.images)>112:
                gdip.GdipDisposeImage(self.images.pop(next(iter(self.images))))
        check(gdip.GdipDrawImageRectI(self.g,self.images[name],x,y,width,height))

    def present(self,app,force=False):
        label=app.notice if app.opened else app.language_badge
        key=(app.opened,app.side,app.xy,app.last_frame,app.pointer,app.locale,label)
        if key==self.previous and not force:
            return
        check(gdip.GdipGraphicsClear(self.g,0))
        if app.opened:
            size=w.SIZE(W,H)
            self.draw(app.last_frame or 'idle00',*ART,*SPRITE)
            for spec in BUBBLES:
                x,y,_,_=bubble_geometry(spec)
                name=f'ui_{spec[0]}_{app.locale}{int(app.pointer==spec[0])}'
                self.draw(name,x,y,spec[3],spec[4])
            if label:
                width=min(W-24,max(80,len(label)*(12 if app.locale=='zh' else 7)))
                x=(W-width)//2
                check(gdip.GdipFillRectangleI(self.g,self.ink,x,0,width,20))
                for cx in (x,x+width):
                    check(gdip.GdipFillEllipseI(self.g,self.ink,cx-10,0,20,20))
                bounds=Bounds(0,0,W,20)
                check(gdip.GdipDrawString(self.g,label,-1,self.font,c.byref(bounds),self.fmt,self.cream))
        else:
            size=w.SIZE(TW,TH)
            self.draw('rest_left' if app.side=='left' else 'rest',0,0,TW,TH)
            if label:
                check(gdip.GdipFillRectangleI(self.g,self.ink,13,1,TW-26,19))
                for cx in (13,TW-13):
                    check(gdip.GdipFillEllipseI(self.g,self.ink,cx-9,1,18,19))
                bounds=Bounds(0,1,TW,19)
                check(gdip.GdipDrawString(self.g,label,-1,self.font,c.byref(bounds),self.fmt,self.cream))
        check(gdip.GdipFlush(self.g,1))
        blend=(c.c_ubyte*4)(0,0,255,1)
        if not update(self.hwnd,None,c.byref(w.POINT(*app.xy)),c.byref(size),
                      self.dc,c.byref(w.POINT()),0,c.byref(blend),2):
            raise c.WinError(c.get_last_error())
        self.previous=key
        self.presentations+=1

    def close(self):
        if not self.token:
            return
        for image in self.images.values():
            gdip.GdipDisposeImage(image)
        gdip.GdipDeleteStringFormat(self.fmt)
        gdip.GdipDeleteFont(self.font)
        gdip.GdipDeleteFontFamily(self.family)
        gdip.GdipDeleteBrush(self.ink)
        gdip.GdipDeleteBrush(self.cream)
        gdip.GdipDeleteGraphics(self.g)
        gdip.GdipDisposeImage(self.buffer)
        gdi.SelectObject(self.dc,self.old)
        gdi.DeleteObject(self.dib)
        gdi.DeleteDC(self.dc)
        gdip.GdiplusShutdown(self.token)
        self.token=None
